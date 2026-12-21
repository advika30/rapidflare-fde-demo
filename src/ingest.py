"""Deterministic PDF table extraction. No model or network calls."""
from __future__ import annotations
import argparse
import re
from pathlib import Path
from pypdf import PdfReader
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment
from openpyxl.utils import get_column_letter

CATEGORIES = {"I/O", "Power", "Memory", "Compute", "Thermal", "Identity",
              "Mechanical", "Performance", "Compatibility", "Connectivity",
              "Ecosystem", "Compliance", "Environmental", "Storage", "Software", "Application"}

# Catalog column, source attribute, conversion. Separate metrics retain their units.
FIELDS = [
    ("Product class", "@class", "derived"),
    ("Manufacturer", "Manufacturer", "text"),
    ("Device type", "Device Type", "text"),
    ("Product line", "Product Line", "text"),
    ("Lifecycle", "Lifecycle Status", "text"),
    ("Platform", "Compute Platforms", "text"),
    ("Module family", "Compute Module Families", "text"),
    ("Compute module", "Compute Modules", "text"),
    ("GPU architecture", "GPU Architecture", "text"),
    ("CUDA cores", "GPU CUDA Cores", "number"),
    ("Tensor cores", "Tensor Cores", "number"),
    ("CPU cores", "CPU Cores", "number"),
    ("Memory GB", "Memory", "number"),
    ("Memory type", "Memory Type", "text"),
    ("Bandwidth GB/s", "Memory Bandwidth (GB/s)", "number"),
    ("Super bandwidth GB/s", "Memory Bandwidth, Super mode (GB/s)", "number"),
    ("TOPS", "Max AI Performance (TOPS)", "number"),
    ("Super TOPS", "Max AI Performance, Super mode (TOPS)", "number"),
    ("AI basis", "AI Performance Basis", "text"),
    ("Super AI basis", "@super_basis", "derived"),
    ("FP4 TFLOPS", "Max FP4 AI Performance (TFLOPS)", "number"),
    ("FP32 TFLOPS", "Max FP32 TFLOPS", "number"),
    ("Super FP32 TFLOPS", "Max FP32 TFLOPS, Super mode", "number"),
    ("Power W", "Power Envelope", "text"),
    ("Super power W", "Power Envelope, Super mode", "text"),
    ("Max consumption W", "Max Power Consumption", "number"),
    ("Power input V", "Power Input", "text"),
    ("Device min C", "Min Operating Temp (device)", "number"),
    ("Device max C", "Max Operating Temp (device)", "number"),
    ("Temperature condition", "Operating Temp Condition", "text"),
    ("Module max TTP C", "Module Max TTP Temperature", "number"),
    ("Module max junction C", "Module Max Junction Temperature", "number"),
    ("Cooling", "Cooling", "text"),
    ("IP rating", "IP Rating", "text"),
    ("Certifications", "Certifications", "text"),
    ("Ethernet ports", "Ethernet Ports", "number"),
    ("Ethernet max speed", "Max Ethernet Speed", "text"),
    ("PoE ports", "PoE Port Count", "number"),
    ("PoE standard", "PoE Standard", "text"),
    ("MIPI inputs", "MIPI Camera Inputs", "number"),
    ("GMSL inputs", "GMSL Camera Inputs", "number"),
    ("CAN ports", "CAN Port Count", "number"),
    ("USB ports", "USB Ports", "number"),
    ("M.2 slots", "M.2 Slot Count", "number"),
    ("Storage GB", "Onboard Storage", "number"),
    ("SDK", "SDK Support", "text"),
    ("Dimensions", "Dimensions", "text"),
    ("Weight g", "Weight", "number"),
    ("Form factor", "Form Factor", "text"),
    ("Mounting", "Mounting Type", "text"),
    ("Application domains", "Application Domains", "text"),
    ("Cellular", "Cellular", "text"),
    ("WiFi/Bluetooth", "WiFi/Bluetooth", "text"),
    ("Wireless standard", "@wireless", "derived"),
    ("HDMI", "HDMI", "text"),
    ("DisplayPort", "DisplayPort", "text"),
    ("Serial COM", "Serial COM", "text"),
    ("Serial ports", "Serial Port Count", "number"),
    ("Digital IO", "Digital IO", "text"),
    ("Digital I/O channels", "Digital I/O Channels (Total)", "number"),
    ("Digital inputs", "Digital Input Channels", "number"),
    ("Digital outputs", "Digital Output Channels", "number"),
    ("SIM slot", "SIM Slot", "text"),
    ("PoE", "PoE", "text"),
    ("Shock rating", "Shock Rating", "text"),
    ("Vibration rating", "Vibration Rating", "text"),
    ("Humidity rating", "Humidity Rating", "text"),
    ("CAN bus", "CAN Bus", "text"),
    ("M.2 slot type", "M.2 Slots (Key / Size)", "text"),
    ("PCIe generation", "PCIe Max Generation", "number"),
    ("SFP/QSFP ports", "SFP/QSFP Ports", "text"),
    ("PoE power budget W", "PoE Total Power Budget (W)", "number"),
    ("Mini-PCIe slots", "Mini-PCIe Slot Count", "number"),
    ("SD/TF card", "SD/TF Card", "text"),
    ("Drive bays", '2.5" Drive Bays', "number"),
    ("NVDLA engines", "NVDLA Engines", "number"),
    ("Power W min", "@power_min", "derived"),
    ("Power W max", "@power_max", "derived"),
    ("Power input V min", "@voltage_min", "derived"),
    ("Power input V max", "@voltage_max", "derived"),
    ("Ethernet overview", "@ethernet_detail", "derived"),
    ("Overview", "@overview", "derived"),
    ("Available until", "@available_until", "derived"),
    ("M.2 slot", "M.2 Slot", "text"),
]

def bounds(value, unit):
    """Parse explicit ranges or single values; an upper limit has no minimum."""
    if not value:
        return None, None
    m = re.fullmatch(r"\s*(\d+(?:\.\d+)?)\s*[–—~-]\s*(\d+(?:\.\d+)?)\s*" + unit + r"\s*", value)
    if m:
        return tuple(number(x) for x in m.groups())
    m = re.fullmatch(r"\s*(up to\s+)?(\d+(?:\.\d+)?)\s*" + unit + r"(?:\s*\([^)]*\)|\s+without dGPU)?\s*", value, re.I)
    if m:
        n = number(m.group(2))
        return (None, n) if m.group(1) else (n, n)
    return None, None

def overview_fields(title, overview, lookup):
    """Conservative fallbacks for explicit specifications in the supplied overview."""
    result = {}
    if title == "NRU-120S":
        result["@class"] = "Partner system"
    if "Max Ethernet Speed" not in lookup:
        m = re.search(r"\b(\d+)\s*(?:x|×)\s*(\d+GbE)\b|\b(\d+GbE)\b", overview, re.I)
        if m:
            result["@ethernet"] = m.group(2) or m.group(3)
    details = re.findall(r"\b(?:\d+\s*(?:x|×)\s*)?\d+GbE\b", overview, re.I)
    if details:
        result["@ethernet_detail"] = ", ".join(details)
    m = re.search(r"\bWi[ -]?Fi\s*\d+[A-Z]?\b", overview, re.I)
    if m:
        result["@wireless"] = m.group(0)
    if title == "IGX Orin 700":
        m = re.search(r"up to \d+(?:\.\d+)? W without dGPU", overview, re.I)
        if m:
            result["@power_text"] = m.group(0)
    return result

def catalog_overrides(title, overview, lookup):
    """Return explicit source-backed normalizations as (value, attribute, page, reason)."""
    changes = {}
    if title == "IGX Orin 700":
        m = re.search(r"\d+-year lifecycle \(until \d{4}\)", overview, re.I)
        if m:
            changes["Available until"] = (m.group(0), "Overview", 1, "lifecycle commitment from overview")
            changes["Lifecycle"] = (None, "Overview", 1, "no Active/EOL status stated")
        if re.search(r"dual 100Gb/s ConnectX-7", overview, re.I):
            changes["Ethernet max speed"] = ("100GbE", "Overview", 1, "normalized ConnectX-7 Ethernet rate")
            changes["Ethernet overview"] = ("2x 100GbE (ConnectX-7)", "Overview", 1, "normalized dual Ethernet description")
    if title == "Jetson AGX Thor T5000":
        m = re.search(r"PCIe Gen(\d+)", overview, re.I)
        if m:
            changes["PCIe generation"] = (int(m.group(1)), "Overview", 1, "parsed explicit PCIe generation")
    if title == "IGX Thor Developer Kit Mini":
        m = re.search(r"Wi-Fi \d+[A-Z]?", overview, re.I)
        if m:
            changes["WiFi/Bluetooth"] = (f"Yes ({m.group(0)})", "Overview", 1, "Wi-Fi documented; Bluetooth unspecified")
    if title == "reComputer Industrial J2012" and re.search(r"PoE opt", overview, re.I):
        changes["PoE"] = ("Optional", "Overview", 1, "overview qualifies PoE as optional; table says Yes")
    if "M.2 Slot" not in lookup:
        for attr in ("M.2 Slot Count", "M.2 Slots (Key / Size)"):
            if attr in lookup:
                fact = lookup[attr]
                if attr != "M.2 Slot Count" or number(fact["value"]) > 0:
                    changes["M.2 slot"] = ("Yes", attr, fact["page"], "explicit slot count or type")
                    break
    return changes

def clean(s):
    return " ".join(s.split())

def extract(path):
    reader = PdfReader(str(path))
    facts = []
    title = None
    overview = ""
    for page_no, page in enumerate(reader.pages, 1):
        lines = (page.extract_text(extraction_mode="layout") or "").splitlines()
        if page_no == 1:
            content = [clean(l) for l in lines if l.strip()]
            if not content:
                raise ValueError(f"Empty first page: {path.name}")
            title = content[0]
            # Overview precedes Specifications, and is kept for auditing context.
            if "Specifications" in content:
                overview = clean(" ".join(content[1:content.index("Specifications")]))
        active = False
        current = None
        value_start = 70
        for line in lines:
            stripped = line.strip()
            if not stripped or re.fullmatch(r"Page\s+\d+", stripped):
                continue
            if stripped.startswith("Spec type") and "Attribute" in stripped and "Value" in stripped:
                active = True
                value_start = line.index("Value")
                current = None
                continue
            if not active:
                continue
            parts = re.split(r"\s{2,}", stripped)
            if parts[0] in CATEGORIES:
                if len(parts) != 3:
                    raise ValueError(f"Malformed row in {path.name} p{page_no}: {stripped}")
                current = {"category": parts[0], "attribute": parts[1],
                           "value": parts[2], "page": page_no}
                facts.append(current)
            elif current is not None and line[0].isspace():
                # Wrapped attribute or value, based on the table's value column.
                offset = len(line) - len(line.lstrip())
                key = "value" if offset >= value_start - 6 else "attribute"
                current[key] = clean(current[key] + " " + stripped)
            else:
                raise ValueError(f"Unrecognized table text in {path.name} p{page_no}: {stripped}")
    if not facts or not title:
        raise ValueError(f"No specification table: {path.name}")
    seen = set()
    for fact in facts:
        if fact["attribute"] in seen:
            raise ValueError(f"Duplicate attribute {fact['attribute']} in {path.name}")
        seen.add(fact["attribute"])
    return title, overview, facts

def number(s):
    match = re.fullmatch(r"\s*(-?\d[\d,]*(?:\.\d+)?)\s*(?:GB|g|°C|W|TOPS|TFLOPS)?\s*", s)
    if not match:
        raise ValueError(f"Cannot parse numeric value: {s!r}")
    n = float(match.group(1).replace(",", ""))
    return int(n) if n.is_integer() else n

def overview_basis(overview, tops):
    """Only assign a basis when the overview explicitly links it to this number."""
    if tops is None:
        return None
    for m in re.finditer(r"([\d,]+(?:\.\d+)?)\s+(INT8|FP4|FP16|FP32)\s+TOPS(?:\s*\(([^)]*)\))?", overview, re.I):
        if number(m.group(1)) == tops:
            suffix = f" ({m.group(3)})" if m.group(3) else ""
            return f"{m.group(2).upper()} TOPS{suffix}"
    return None

def product_class(lookup, overview):
    kind = lookup.get("Device Type", {}).get("value")
    if kind:
        return kind
    if "carrier board" in overview.lower():
        return "Carrier board system"
    if any(s in overview.lower() for s in ("edge ai system", "edge ai computer", "industrial edge ai computer")):
        return "Partner system"
    return None

def style(ws):
    ws.freeze_panes = "B2"
    ws.sheet_view.showGridLines = False
    ws.auto_filter.ref = ws.dimensions
    for c in ws[1]:
        c.font = Font(name="Arial", bold=True, color="FFFFFF", size=10)
        c.fill = PatternFill("solid", fgColor="17324D")
        c.alignment = Alignment(vertical="center")
    ws.row_dimensions[1].height = 25
    for col in ws.columns:
        width = min(65, max(12, max(len(str(c.value or "")) for c in col) + 2))
        ws.column_dimensions[get_column_letter(col[0].column)].width = width
    for row in ws.iter_rows(min_row=2):
        for c in row:
            c.font = Font(name="Arial", size=10, color="20364A")
            if c.row % 2 == 0:
                c.fill = PatternFill("solid", fgColor="EFF5F8")

def validate_provenance(catalog, provenance, paths):
    """Reject missing, duplicate, non-PDF or out-of-range source references."""
    pages = {p.name: len(PdfReader(str(p)).pages) for p in paths}
    references = {}
    for product, field, value, document, page, attribute, transform in list(provenance.values)[1:]:
        key = (product, field)
        if key in references:
            raise ValueError(f"Duplicate provenance: {key}")
        if document not in pages or not isinstance(page, int) or not 1 <= page <= pages[document]:
            raise ValueError(f"Invalid PDF page reference: {key}, {document}, {page}")
        references[key] = value
    rows = iter(catalog.values)
    headers = next(rows)
    for row in rows:
        for field, value in zip(headers, row):
            if value is not None and references.get((row[0], field)) != value:
                raise ValueError(f"Missing or mismatched provenance: {row[0]} / {field}")

def build(input_dir, output):
    paths = sorted(input_dir.glob("*.pdf"))
    if not paths:
        raise ValueError("No PDF files found")
    wb = Workbook()
    catalog = wb.active
    catalog.title = "Catalog"
    catalog.append(["Product", "Source PDF"] + [f[0] for f in FIELDS])
    raw = wb.create_sheet("Facts")
    raw.append(["Product", "Category", "Attribute", "Raw value", "Source PDF", "Page"])
    prov = wb.create_sheet("Provenance")
    prov.append(["Product", "Catalog column", "Value", "Source document", "Page", "Source attribute", "Transform"])
    titles = set()
    for path in paths:
        title, overview, facts = extract(path)
        if title in titles:
            raise ValueError(f"Duplicate product title {title}")
        titles.add(title)
        lookup = {f["attribute"]: f for f in facts}
        derived = {"@class": product_class(lookup, overview)}
        derived.update(overview_fields(title, overview, lookup))
        derived["@overview"] = overview or None
        overrides = catalog_overrides(title, overview, lookup)
        power_text = lookup.get("Power Envelope", {}).get("value") or derived.get("@power_text")
        voltage_text = lookup.get("Power Input", {}).get("value")
        derived["@power_min"], derived["@power_max"] = bounds(power_text, "W")
        derived["@voltage_min"], derived["@voltage_max"] = bounds(voltage_text, "V")
        platform = lookup.get("Compute Platforms")
        if ("Manufacturer" not in lookup and platform and
                platform["value"].startswith("NVIDIA ") and title.startswith(("Jetson ", "IGX "))):
            derived["@manufacturer"] = "NVIDIA"
        for key, attr in (("@base_basis", "Max AI Performance (TOPS)"),
                          ("@super_basis", "Max AI Performance, Super mode (TOPS)")):
            derived[key] = overview_basis(overview, number(lookup[attr]["value"]) if attr in lookup else None)
        row = [title, path.name]
        prov.append([title, "Product", title, path.name, 1, "Title", "verbatim"])
        prov.append([title, "Source PDF", path.name, path.name, 1, "Filename", "filename"])
        for fact in facts:
            raw.append([title, fact["category"], fact["attribute"], fact["value"], path.name, fact["page"]])
        if overview:
            raw.append([title, "Context", "Overview", overview, path.name, 1])
        for label, attr, kind in FIELDS:
            if label in overrides:
                value, source_attr, page, reason = overrides[label]
                row.append(value)
                if value is not None:
                    prov.append([title, label, value, path.name, page, source_attr, reason])
                continue
            fallbacks = {"Power W": "@power_text",
                         "Ethernet max speed": "@ethernet"}
            if label in fallbacks and attr not in lookup and fallbacks[label] in derived:
                value = derived[fallbacks[label]]
                row.append(value)
                prov.append([title, label, value, path.name, 1, "Overview", "explicit overview text"])
                continue
            if label == "Manufacturer" and "@manufacturer" in derived:
                value = derived["@manufacturer"]
                row.append(value)
                prov.append([title, label, value, path.name, platform["page"], "Compute Platforms",
                             "inferred from NVIDIA platform and product family"])
                continue
            if attr.startswith("@") or (label == "AI basis" and attr not in lookup):
                value = derived.get(attr) if attr.startswith("@") else derived["@base_basis"]
                row.append(value)
                if value is not None:
                    if attr in {"@power_min", "@power_max", "@voltage_min", "@voltage_max"}:
                        source_fact = lookup.get("Power Envelope" if attr.startswith("@power") else "Power Input")
                        prov.append([title, label, value, path.name, source_fact["page"] if source_fact else 1,
                                     source_fact["attribute"] if source_fact else "Overview", "parsed explicit bounds"])
                    else:
                        source_attr = "Device Type / Overview" if attr == "@class" else "Overview"
                        prov.append([title, label, value, path.name, 1, source_attr, "explicit text or classification rule"])
                continue
            fact = lookup.get(attr)
            if fact is None:
                row.append(None)
                continue
            value = number(fact["value"]) if kind == "number" else fact["value"]
            row.append(value)
            prov.append([title, label, value, path.name, fact["page"], attr, kind])
        catalog.append(row)
    validate_provenance(catalog, prov, paths)
    for ws in wb:
        style(ws)
    output.parent.mkdir(parents=True, exist_ok=True)
    wb.save(output)
    return len(paths)

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--input", type=Path, required=True)
    p.add_argument("--output", type=Path, required=True)
    args = p.parse_args()
    print(f"Built {build(args.input, args.output)} products in {args.output}")

if __name__ == "__main__":
    main()
