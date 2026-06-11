import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import matplotlib.ticker as ticker
from docx import Document
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml.ns import qn
from docx.oxml import OxmlElement
import os

OUTPUT_DIR = os.path.dirname(os.path.abspath(__file__))

# ── Experimental data ──────────────────────────────────────────────────────────
scenarios = ["Random", "Sorted", "Reverse", "Duplicates"]

data = {
    "Merge Sort": {
        "total":   [0.845, 0.629, 0.650, 0.802],
        "avg_us":  [1690.904, 1257.448, 1299.015, 1603.284],
    },
    "Quick Sort": {
        "total":   [0.599, 0.462, 0.484, 0.159],
        "avg_us":  [1197.871, 923.901, 968.257, 317.777],
    },
    "Heap Sort": {
        "total":   [1.003, 1.065, 0.877, 0.899],
        "avg_us":  [2006.113, 2129.501, 1754.890, 1797.218],
    },
}

colors = {"Merge Sort": "#2196F3", "Quick Sort": "#4CAF50", "Heap Sort": "#FF5722"}
markers = {"Merge Sort": "o", "Quick Sort": "s", "Heap Sort": "^"}

# ── Plot helpers ───────────────────────────────────────────────────────────────
def make_plot(metric, ylabel, title, filename):
    fig, ax = plt.subplots(figsize=(8, 4.5))
    for algo, d in data.items():
        ax.plot(scenarios, d[metric], label=algo,
                color=colors[algo], marker=markers[algo],
                linewidth=2, markersize=7)
    ax.set_title(title, fontsize=13, fontweight='bold', pad=12)
    ax.set_xlabel("Input Scenario", fontsize=11)
    ax.set_ylabel(ylabel, fontsize=11)
    ax.legend(fontsize=10)
    ax.grid(True, linestyle='--', alpha=0.5)
    fig.tight_layout()
    path = os.path.join(OUTPUT_DIR, filename)
    fig.savefig(path, dpi=150)
    plt.close(fig)
    return path

plot_avg  = make_plot("avg_us", "Avg. Time per List (μs)",
                      "Average Sort Time per List by Scenario", "plot_avg.png")
plot_total = make_plot("total", "Total Time (seconds)",
                       "Total Sort Time by Scenario (500 lists × 1 000 elements)", "plot_total.png")

# ── Document ───────────────────────────────────────────────────────────────────
doc = Document()

# Narrow margins
for section in doc.sections:
    section.left_margin   = Inches(1.0)
    section.right_margin  = Inches(1.0)
    section.top_margin    = Inches(1.0)
    section.bottom_margin = Inches(1.0)

def heading(doc, text, level=1):
    p = doc.add_heading(text, level=level)
    p.alignment = WD_ALIGN_PARAGRAPH.LEFT
    return p

def body(doc, text):
    p = doc.add_paragraph(text)
    p.paragraph_format.space_after = Pt(6)
    return p

def shade_row(row, hex_color):
    for cell in row.cells:
        tc = cell._tc
        tcPr = tc.get_or_add_tcPr()
        shd = OxmlElement('w:shd')
        shd.set(qn('w:val'), 'clear')
        shd.set(qn('w:color'), 'auto')
        shd.set(qn('w:fill'), hex_color)
        tcPr.append(shd)

# ── Title ──────────────────────────────────────────────────────────────────────
title = doc.add_heading("P1 – Experimental Comparison of Sorting Algorithms", 0)
title.alignment = WD_ALIGN_PARAGRAPH.CENTER

doc.add_paragraph("Analysis Report  |  Merge Sort · Quick Sort · Heap Sort"
                  ).alignment = WD_ALIGN_PARAGRAPH.CENTER
doc.add_paragraph("500 lists × 1 000 elements per scenario"
                  ).alignment = WD_ALIGN_PARAGRAPH.CENTER
doc.add_paragraph()

# ── 1. Results Tables ──────────────────────────────────────────────────────────
heading(doc, "1. Experimental Results", level=1)

def add_table(doc, metric_key, col_label, fmt):
    table = doc.add_table(rows=1, cols=5)
    table.style = 'Table Grid'
    table.alignment = WD_TABLE_ALIGNMENT.CENTER

    hdr = table.rows[0].cells
    hdr[0].text = "Algorithm"
    for i, s in enumerate(scenarios):
        hdr[i+1].text = s
    shade_row(table.rows[0], "1F497D")
    for cell in table.rows[0].cells:
        run = cell.paragraphs[0].runs[0]
        run.bold = True
        run.font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)
        cell.paragraphs[0].alignment = WD_ALIGN_PARAGRAPH.CENTER

    row_colors = ["D9E2F3", "FFFFFF", "D9E2F3"]
    for idx, algo in enumerate(data):
        row = table.add_row().cells
        row[0].text = algo
        for i, s in enumerate(scenarios):
            row[i+1].text = fmt.format(data[algo][metric_key][i])
        shade_row(table.rows[idx+1], row_colors[idx % 2])
        for cell in table.rows[idx+1].cells:
            cell.paragraphs[0].alignment = WD_ALIGN_PARAGRAPH.CENTER

    doc.add_paragraph()

heading(doc, "Table 1 – Average Time per List (μs)", level=2)
add_table(doc, "avg_us", "Avg μs", "{:.3f}")

heading(doc, "Table 2 – Total Sorting Time (seconds) — 500 lists", level=2)
add_table(doc, "total", "Seconds", "{:.3f}")

# ── 2. Plots ───────────────────────────────────────────────────────────────────
heading(doc, "2. Performance Plots", level=1)

doc.add_picture(plot_avg, width=Inches(5.8))
doc.paragraphs[-1].alignment = WD_ALIGN_PARAGRAPH.CENTER

body(doc,
     "Figure 1 – Average sort time per list (in microseconds) across the four input "
     "scenarios. Quick Sort is the fastest overall, with a striking drop on the "
     "Duplicates scenario thanks to its three-way partition that groups equal elements "
     "together and avoids redundant comparisons. Merge Sort is mid-tier and stays "
     "relatively stable. Heap Sort is the slowest in all scenarios due to its high "
     "constant factor from repeated heap-property repairs, even though its asymptotic "
     "complexity is identical to the other two algorithms.")

doc.add_paragraph()
doc.add_picture(plot_total, width=Inches(5.8))
doc.paragraphs[-1].alignment = WD_ALIGN_PARAGRAPH.CENTER

body(doc,
     "Figure 2 – Total time to sort 500 lists of 1 000 elements per scenario. "
     "The relative ordering of algorithms mirrors Figure 1. Quick Sort's dramatic "
     "advantage on the Duplicates scenario is even more visible at scale: it sorts all "
     "500 lists in under 0.16 s, roughly 4× faster than Merge Sort and 5.6× faster "
     "than Heap Sort on the same scenario. The Sorted and Reverse scenarios produce "
     "very similar totals for all three algorithms, confirming that worst-case "
     "degradation was avoided by good pivot/structure choices.")

# ── 3. Analysis ───────────────────────────────────────────────────────────────
heading(doc, "3. Analysis", level=1)

heading(doc, "3.1  Which LLM Predictions Were Correct?", level=2)
body(doc,
     "The LLM's asymptotic predictions were largely accurate. It correctly stated "
     "that Merge Sort runs in Θ(n log n) for all input types, and the data confirms "
     "this: total times range from 0.629 s (Sorted) to 0.845 s (Random), a narrow "
     "band consistent with a stable divide-and-conquer structure.\n\n"
     "The LLM also correctly predicted that Heap Sort runs in Θ(n log n) regardless "
     "of input order, and indeed its times vary modestly (0.877–1.065 s). Its "
     "prediction that Quick Sort can be Θ(n log n) with good pivot selection was "
     "confirmed: the middle-element pivot used in our implementation prevented the "
     "Θ(n²) degradation the LLM warned about for sorted and reverse-sorted inputs.")

heading(doc, "3.2  Which LLM Predictions Were Misleading or Oversimplified?", level=2)
body(doc,
     "The LLM focused exclusively on asymptotic complexity and provided no guidance "
     "on constant factors. In practice, all three algorithms are Θ(n log n), yet "
     "Heap Sort was consistently 1.5–2× slower than Quick Sort. The LLM's framing "
     "implied rough equivalence among Θ(n log n) algorithms, which is misleading.\n\n"
     "The LLM also did not predict the dramatic performance advantage Quick Sort "
     "achieves on Duplicates arrays (317 μs avg, compared to 1 198 μs on Random). "
     "It mentioned three-way partitioning as a possibility, but did not suggest it "
     "would yield a 3.7× speedup. This was an understatement.\n\n"
     "Finally, the LLM presented the sorted-input danger for Quick Sort as a serious "
     "risk without noting that a simple middle-element pivot fully mitigates it.")

heading(doc, "3.3  Where Did the Human Hypothesis Differ from the LLM?", level=2)
body(doc,
     "The human predictions reasoned structurally rather than asymptotically. For "
     "example, the human hypothesis explicitly linked sorted-input risk for Quick Sort "
     "to the specific pivot choice, not just to the abstract algorithm, showing "
     "awareness that implementation details matter.\n\n"
     "The human also predicted that Merge Sort would show little variation across "
     "scenarios because its divide step is unconditional – this was more precise than "
     "the LLM's generic 'Θ(n log n) in all cases.'\n\n"
     "On Duplicates, the human correctly anticipated that two-way partitioning could "
     "degrade and that three-way partitioning would help, which aligns with the "
     "observed speedup. The LLM mentioned this as a footnote rather than a "
     "central prediction.")

heading(doc, "3.4  What Did We Learn?", level=2)

heading(doc, "Algorithm Analysis", level=3)
body(doc,
     "Asymptotic complexity is necessary but not sufficient for comparing algorithms. "
     "Heap Sort's Θ(n log n) guarantee comes with a high constant factor because each "
     "extraction requires sifting down through the heap. Merge Sort's overhead lies in "
     "memory allocation for subarrays. Quick Sort's three-way partition allows it to "
     "reduce the effective problem size dramatically when duplicates are present. "
     "These distinctions are invisible to Big-O analysis but are decisive in practice.")

heading(doc, "Empirical Evaluation", level=3)
body(doc,
     "Running controlled experiments under multiple input scenarios revealed patterns "
     "that theory alone would not surface. The Duplicates scenario being Quick Sort's "
     "best case (not just 'not bad') is a discovery made only through measurement. "
     "Empirical evaluation also validates that theoretical worst cases (e.g., sorted "
     "input for Quick Sort) can be engineered away without changing the theoretical "
     "class of the algorithm.")

heading(doc, "Limitations of Generative AI", level=3)
body(doc,
     "The LLM produced correct and well-structured asymptotic analysis but had two "
     "clear limitations: (1) it could not quantify constant factors or predict "
     "relative real-world speeds among algorithms with the same Big-O; and "
     "(2) it presented possibilities (e.g., three-way partitioning) without "
     "assigning them probabilities or magnitudes. The predictions were safe and "
     "defensible but not actionable for someone who needs to choose between "
     "implementations. Empirical data is irreplaceable for that purpose.")

# ── Save ───────────────────────────────────────────────────────────────────────
out_path = os.path.join(OUTPUT_DIR, "P1-Analysis.docx")
doc.save(out_path)
print(f"Saved: {out_path}")
