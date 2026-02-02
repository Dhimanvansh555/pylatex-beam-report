from pathlib import Path
import pandas as pd
from pylatex import (
    Document, Section, Subsection, Command, Figure, Table, Tabular,
    NoEscape, Package, NewPage
)

BASE_DIR = Path(__file__).resolve().parent
EXCEL_FILE = BASE_DIR / "Force Table.xlsx"
IMAGE_FILE = BASE_DIR / "Simply Supported Beam.png"
OUTPUT_PDF = BASE_DIR / "Simply_Supported_Beam_Report"

df = pd.read_excel(EXCEL_FILE)
df.columns = df.columns.str.strip()

x_vals = df["x"].to_numpy()
shear = df["Shear force"].to_numpy()
moment = df["Bending Moment"].to_numpy()

doc = Document(
    OUTPUT_PDF,
    documentclass="article",
    document_options=["12pt"]
)

doc.packages.append(Package("geometry", options=["margin=1in"]))
doc.packages.append(Package("graphicx"))
doc.packages.append(Package("float"))
doc.packages.append(Package("pgfplots"))
doc.packages.append(Package("tikz"))
doc.append(NoEscape(r"\pgfplotsset{compat=1.18}"))

doc.preamble.append(Command("title", "Simply Supported Beam Analysis Report"))
doc.preamble.append(Command("author", "Generated using Python & PyLaTeX"))
doc.preamble.append(Command("date", NoEscape(r"\today")))
doc.append(NoEscape(r"\maketitle"))
doc.append(NewPage())

doc.append(NoEscape(r"\tableofcontents"))
doc.append(NewPage())

with doc.create(Section("Introduction")):
    doc.append(
        "This report presents the shear force and bending moment diagrams "
        "for a simply supported beam. The data is read from an Excel file "
        "exported from MIDAS."
    )

    with doc.create(Subsection("Beam Description")):
        with doc.create(Figure(position="H")) as fig:
            fig.add_image(str(IMAGE_FILE), width=NoEscape("0.8\\textwidth"))
            fig.add_caption("Simply Supported Beam Configuration")

with doc.create(Section("Input Data")):
    with doc.create(Table(position="H")):
        with doc.create(Tabular("|c|c|c|")) as table:
            table.add_hline()
            table.add_row(("x", "Shear force", "Bending Moment"))
            table.add_hline()
            for _, row in df.iterrows():
                table.add_row((row["x"], row["Shear force"], row["Bending Moment"]))
            table.add_hline()

with doc.create(Section("Analysis")):

    with doc.create(Subsection("Shear Force Diagram")):
        coords = " ".join(f"({x},{v})" for x, v in zip(x_vals, shear))
        doc.append(NoEscape(r"""
\begin{tikzpicture}
\begin{axis}[
    title={Shear Force Diagram},
    xlabel={Beam Length (m)},
    ylabel={Shear Force (kN)},
    grid=both,
    width=14cm,
    height=7cm,
    axis lines=middle
]
\addplot[blue, thick] coordinates {
""" + coords + r"""
};
\end{axis}
\end{tikzpicture}
"""))

    with doc.create(Subsection("Bending Moment Diagram")):
        coords = " ".join(f"({x},{m})" for x, m in zip(x_vals, moment))
        doc.append(NoEscape(r"""
\begin{tikzpicture}
\begin{axis}[
    title={Bending Moment Diagram},
    xlabel={Beam Length (m)},
    ylabel={Bending Moment (kN·m)},
    grid=both,
    width=14cm,
    height=7cm,
    axis lines=middle
]
\addplot[red, thick] coordinates {
""" + coords + r"""
};
\end{axis}
\end{tikzpicture}
"""))


with doc.create(Section("Summary")):
    doc.append(
        "The Shear Force Diagram (SFD) and Bending Moment Diagram (BMD) "
        "are plotted directly from the Excel data obtained from MIDAS."
    )

doc.generate_pdf(clean_tex=False)
print("PDF Report Generated Successfully!")
