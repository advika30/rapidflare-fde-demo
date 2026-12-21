"""Deterministic catalog tools and offline fallback planner."""
from __future__ import annotations
import argparse
import json
import re
import sys
from pathlib import Path
from openpyxl import load_workbook

ROOT = Path(__file__).resolve().parents[1]
FIELDS = {
    "Product class", "Manufacturer", "Device type", "Product line", "Lifecycle",
    "Platform", "Module family", "Compute module", "GPU architecture", "CUDA cores",
    "Tensor cores", "CPU cores", "Memory GB", "Memory type", "Bandwidth GB/s",
    "Super bandwidth GB/s", "TOPS", "Super TOPS", "AI basis", "Super AI basis",
    "FP4 TFLOPS", "FP32 TFLOPS", "Super FP32 TFLOPS", "Power W", "Super power W",
    "Max consumption W", "Power input V", "Device min C", "Device max C",
    "Temperature condition", "Module max TTP C", "Module max junction C",
    "Cooling", "IP rating", "Certifications", "Ethernet ports", "Ethernet max speed",
    "PoE ports", "PoE standard", "MIPI inputs", "GMSL inputs", "CAN ports",
    "USB ports", "M.2 slots", "Storage GB", "SDK", "Dimensions", "Weight g",
    "Form factor", "Mounting", "Application domains", "Cellular", "WiFi/Bluetooth",
    "Base max power W",
    "Wireless standard", "HDMI", "DisplayPort", "Serial COM", "Serial ports",
    "Digital IO", "Digital I/O channels", "Digital inputs", "Digital outputs",
    "SIM slot", "PoE", "Shock rating", "Vibration rating", "Humidity rating",
    "CAN bus", "M.2 slot type", "PCIe generation", "SFP/QSFP ports",
    "PoE power budget W", "Mini-PCIe slots", "SD/TF card", "Drive bays", "NVDLA engines",
    "Power W min", "Power W max", "Power input V min", "Power input V max",
    "Ethernet overview",
    "Overview", "Available until", "M.2 slot",
}
NUMERIC = {"CUDA cores", "Tensor cores", "CPU cores", "Memory GB", "Bandwidth GB/s",
           "Super bandwidth GB/s", "TOPS", "Super TOPS", "FP4 TFLOPS", "FP32 TFLOPS",
           "Super FP32 TFLOPS", "Max consumption W", "Device min C", "Device max C",
           "Module max TTP C", "Module max junction C", "Ethernet ports", "PoE ports",
           "MIPI inputs", "GMSL inputs", "CAN ports", "USB ports", "M.2 slots",
           "Storage GB", "Weight g", "Base max power W"}
NUMERIC.update({"Serial ports", "Digital I/O channels", "Digital inputs", "Digital outputs",
                "PoE power budget W", "Mini-PCIe slots", "Drive bays", "NVDLA engines",
                "Power W min", "Power W max", "Power input V min", "Power input V max",
                "PCIe generation"})
DEFAULT_FIELDS = ["Product class", "Memory GB", "TOPS", "AI basis", "Super TOPS",
                  "Super AI basis", "FP4 TFLOPS", "Power W", "Super power W"]

def norm(s):
    return re.sub(r"[^a-z0-9]+", " ", str(s).lower()).strip()

class Catalog:
    def __init__(self, path):
        wb = load_workbook(path, read_only=True, data_only=True)
        rows = iter(wb["Catalog"].values)
        headers = next(rows)
        self.products = {r[0]: dict(zip(headers, r)) for r in rows}
        self.sources = {}
        for product, field, value, pdf, page, attr, transform in list(wb["Provenance"].values)[1:]:
            self.sources[(product, field)] = (pdf, page)
        wb.close()

    def cell(self, product, field):
        original = "Power W max" if field == "Base max power W" else field
        value = self.products[product].get(original)
        source = self.sources.get((product, original))
        return value, source

    def mentioned(self, question):
        q = " " + norm(question) + " "
        matches = []
        for p in sorted(self.products, key=len, reverse=True):
            aliases = [p]
            if p.startswith("Jetson "):
                aliases.append(p[len("Jetson "):])
            for alias in aliases:
                needle = " " + norm(alias) + " "
                if needle in q:
                    matches.append(p)
                    q = q.replace(needle, " ", 1)
                    break
        return matches

def condition(field, op, value):
    return {"field": field, "op": op, "value": value}

def offline_plan(q, catalog):
    """Conservative grammar for common demo questions. Unsupported requests are explicit."""
    n = norm(q)
    names = catalog.mentioned(q)
    cold = re.fullmatch(r"\s*(?:which products have|find products with)\s+PoE,?\s+CAN\s+and\s+work at\s*(-?\d+(?:\.\d+)?)\s*°?\s*C\s+or lower\??\s*", q, re.I)
    if cold:
        temp = float(cold.group(1))
        return {"action": "filter", "filters": [condition("PoE", "supports", "Yes"),
                condition("CAN bus", "eq", "Yes"), condition("Device min C", "lte", temp),
                condition("Device max C", "gte", temp)],
                "fields": ["PoE", "CAN bus", "Device min C", "Device max C",
                           "Temperature condition", "Lifecycle"]}
    if len(names) == 1 and ("price" in n.split() or "lead time" in n):
        overview = catalog.cell(names[0], "Overview")[0] or ""
        if not re.search(r"\$\s*\d", overview):
            return {"action": "unavailable", "product": names[0],
                    "requested": [f for f in ("price", "lead time") if f in n]}
    if len(names) == 1 and "price" in n.split():
        overview = catalog.cell(names[0], "Overview")[0] or ""
        if re.search(r"\$\s*\d", overview):
            return {"action": "lookup", "products": names, "fields": ["Overview"]}
        return {"action": "unsupported"}
    if any(word in n.split() for word in ("price", "pricing", "cost", "costs", "stock", "availability", "latency", "benchmark")):
        return {"action": "unsupported"}
    if n.startswith("recommend "):
        if not re.fullmatch(r"recommend (?:a |an )?(?:fanless )?(?:railway )?(?:system)(?: for railway cameras| with \d+ gmsl inputs)?", n):
            return {"action": "unsupported"}
        filters = []
        if "fanless" in n:
            filters.append(condition("Cooling", "eq", "Fanless"))
        if "gmsl" in n:
            m = re.search(r"(\d+)\s+GMSL", q, re.I)
            filters.append(condition("GMSL inputs", "gte", int(m.group(1)) if m else 1))
        if "railway" in n or "rail" in n:
            filters.append(condition("Application domains", "contains", "railway"))
        if not filters:
            return {"action": "unsupported"}
        return {"action": "recommend", "filters": filters,
                "fields": ["Cooling", "GMSL inputs", "Application domains", "Lifecycle"]}
    if n.startswith(("find ", "filter ")):
        if re.fullmatch(r"(?:find|filter) (?:products|systems) with poe", n):
            return {"action": "filter", "filters": [condition("PoE", "eq", "Yes")],
                    "fields": ["PoE", "PoE ports", "PoE standard"]}
        limit = re.fullmatch(r"(?:find|filter) (?:products|systems) with (?:base )?(?:maximum |max )?power (under|at most) (\d+(?:\.\d+)?) w", q.lower().strip().rstrip(".?"))
        if limit:
            return {"action": "filter", "filters": [condition("Power W max", "lt" if limit.group(1) == "under" else "lte", float(limit.group(2)))],
                    "fields": ["Power W", "Power W max"]}
        # Reject extra clauses so a constraint cannot silently disappear.
        pattern = (r"(?:find|filter) (?:modules|products) with "
                   r"(?:at least \d+(?:\.\d+)? gb (?:of )?memory"
                   r"(?: and at most \d+(?:\.\d+)? w (?:base )?(?:maximum )?power)?"
                   r"|at most \d+(?:\.\d+)? w (?:base )?(?:maximum )?power)")
        if not re.fullmatch(pattern, q.lower().strip().rstrip(".?")):
            return {"action": "unsupported"}
        filters = []
        mem = re.search(r"at least\s+(\d+(?:\.\d+)?)\s*GB\s+(?:of\s+)?memory", q, re.I)
        power = re.search(r"at most\s+(\d+(?:\.\d+)?)\s*W\s+(?:base\s+)?(?:maximum\s+)?power", q, re.I)
        if mem:
            filters.append(condition("Memory GB", "gte", float(mem.group(1))))
        if power:
            filters.append(condition("Base max power W", "lte", float(power.group(1))))
        if "modules" in n:
            filters.append(condition("Product class", "eq", "System-on-Module"))
        if not filters or not (mem or power):
            return {"action": "unsupported"}
        return {"action": "filter", "filters": filters,
                "fields": ["Product class", "Memory GB", "Power W", "Super power W"]}
    fields = []
    for terms, fs in [
        (("bandwidth",), ["Bandwidth GB/s", "Super bandwidth GB/s"]),
        (("memory", "ram"), ["Memory GB", "Memory type"]),
        (("power", "watts"), ["Power W", "Super power W", "Max consumption W"]),
        (("tops", "performance"), ["TOPS", "AI basis", "Super TOPS", "Super AI basis", "FP4 TFLOPS"]),
        (("cooling",), ["Cooling"]),
        (("ethernet",), ["Ethernet ports", "Ethernet max speed", "Ethernet overview", "PoE ports"]),
        (("temperature",), ["Device min C", "Device max C", "Temperature condition"]),
        (("poe",), ["PoE", "PoE ports", "PoE standard", "PoE power budget W"]),
        (("hdmi",), ["HDMI"]),
        (("displayport",), ["DisplayPort"]),
        (("serial",), ["Serial COM", "Serial ports"]),
        (("humidity",), ["Humidity rating"]),
        (("shock",), ["Shock rating"]),
        (("vibration",), ["Vibration rating"]),
        (("wireless", "wifi"), ["WiFi/Bluetooth", "Wireless standard"]),
        (("m2",), ["M.2 slot", "M.2 slots", "M.2 slot type"]),
        (("pcie",), ["PCIe generation"]),
        (("compatibility", "compatible", "ecc", "safety", "overview", "can"), ["Overview"]),
    ]:
        if any(t in n.split() for t in terms):
            fields.extend(fs)
    if n.startswith("compare ") and len(names) >= 2:
        if " on " in n:
            requested = n.split(" on ", 1)[1]
            topic = r"(?:memory|power|performance|bandwidth|cooling|ethernet|temperature|tops)"
            if not re.fullmatch(topic + r"(?: (?:and )?" + topic + r")*", requested):
                return {"action": "unsupported"}
        return {"action": "compare", "products": names,
                "fields": fields or ["TOPS", "AI basis", "FP4 TFLOPS", "Memory GB", "Lifecycle"]}
    if len(names) == 1 and fields and n.startswith(("what ", "show ", "look up ", "lookup ")):
        return {"action": "lookup", "products": names, "fields": fields}
    return {"action": "unsupported"}

def matches(value, op, target):
    if value is None:
        return False
    if op == "supports":
        return norm(value) in {"yes", "optional"} and norm(target) == "yes"
    if op == "eq":
        return norm(value) == norm(target)
    if op == "contains":
        return norm(target) in norm(value)
    if isinstance(value, (int, float)) and isinstance(target, (int, float)):
        return {"gte": value >= target, "lte": value <= target,
                "gt": value > target, "lt": value < target}.get(op, False)
    return False

def execute(plan, catalog):
    action = plan.get("action")
    if action == "unavailable":
        source = catalog.cell(plan["product"], "Overview")[1]
        cite = f" [{source[0]}, p. {source[1]}]" if source else ""
        return f"{plan['product']}: {', '.join(plan['requested'])} not stated in the catalog.{cite} Ask Sales for a current quote and lead time."
    if action == "unsupported":
        return "The structured catalog cannot answer this request reliably. Ask for a documented spec, comparison, or supported filter. Price, stock and measured latency are not structured catalog fields."
    if action not in {"lookup", "compare", "filter", "recommend"}:
        raise ValueError("Invalid action")
    fields = plan.get("fields") or DEFAULT_FIELDS
    if not isinstance(fields, list) or not fields or any(f not in FIELDS for f in fields):
        raise ValueError("Invalid fields")
    if action in {"lookup", "compare"}:
        products = plan.get("products", [])
        if not isinstance(products, list) or any(p not in catalog.products for p in products):
            raise ValueError("Unknown product")
        if (action == "lookup" and len(products) != 1) or (action == "compare" and len(products) < 2):
            raise ValueError("Wrong number of products")
    else:
        filters = plan.get("filters", [])
        if not isinstance(filters, list) or not filters:
            raise ValueError("A filter is required")
        for f in filters:
            if (not isinstance(f, dict) or f.get("field") not in FIELDS or
                f.get("op") not in {"eq", "contains", "supports", "gte", "lte", "gt", "lt"} or
                not isinstance(f.get("value"), (str, int, float))):
                raise ValueError("Invalid filter")
            if f["op"] in {"gte", "lte", "gt", "lt"} and (f["field"] not in NUMERIC or not isinstance(f["value"], (int, float))):
                raise ValueError("Numeric filter required")
        products = [p for p in catalog.products if all(matches(catalog.cell(p, f["field"])[0], f["op"], f["value"]) for f in filters)]
        fields = list(dict.fromkeys([f["field"] for f in filters] + fields))
        if not products:
            return "No products satisfy all documented requirements. Missing values are excluded; confirm requirements or request the missing specs."
    lines = []
    if action == "recommend":
        lines.append("Documented matches for the requested constraints. Validate integration and availability before selection.")
    if action == "filter":
        lines.append(f"{len(products)} documented match(es). Missing values are excluded.")
    for p in products:
        lines.append(p)
        if action in {"recommend", "filter"} and catalog.cell(p, "Lifecycle")[0] == "EOL":
            source = catalog.cell(p, "Lifecycle")[1]
            lines.append(f"  WARNING: EOL [{source[0]}, p. {source[1]}]")
        for f in fields:
            value, source = catalog.cell(p, f)
            if value is None:
                lines.append(f"  {f}: not stated")
            else:
                cite = (f" [{source[0]}]" if source[1] is None else f" [{source[0]}, p. {source[1]}]") if source else " [source unavailable]"
                lines.append(f"  {f}: {value}{cite}")
    if any(f in fields for f in ("TOPS", "Super TOPS", "FP4 TFLOPS")):
        lines.append("Performance figures depend on precision, sparsity, mode and hardware configuration. Do not rank unlike or unspecified bases as equivalent.")
    if action == "compare" and "TOPS" in fields:
        bases = [catalog.cell(p, "AI basis")[0] for p in products]
        if None in bases or len(set(bases)) > 1:
            lines.append("TOPS bases differ or are not stated. Do not compare these figures directly.")
    return "\n".join(lines)

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("question", nargs="?")
    p.add_argument("--catalog", type=Path, default=ROOT / "catalog/catalog.xlsx")
    args = p.parse_args()
    catalog = Catalog(args.catalog)
    def answer(q):
        plan = offline_plan(q, catalog)
        return execute(plan, catalog)
    if args.question:
        print(answer(args.question))
    else:
        print("Catalog agent. Enter a question, or exit.")
        while True:
            try:
                q = input("> ").strip()
            except EOFError:
                break
            if q.lower() in {"exit", "quit"}:
                break
            if q:
                try:
                    print(answer(q))
                except (ValueError, OSError, KeyError) as exc:
                    print(f"Could not answer: {exc}", file=sys.stderr)

if __name__ == "__main__":
    main()
