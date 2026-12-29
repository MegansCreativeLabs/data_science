
"""
Visualisering av försäljningsdata från AdventureWorks.

Modulen innehåller återanvändbara diagramfunktioner som
separerar visualisering och design från analyslogiken
i projektets Jupyter Notebook.
"""

from pathlib import Path

import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle


# Sparar diagram i projektets figures-mapp
FIGURES_DIR = Path(__file__).resolve().parent.parent / "figures"


def save_figure(fig, filename):
    """Sparar diagrammet som PNG med 300 DPI."""
    FIGURES_DIR.mkdir(parents=True, exist_ok=True)
    fig.savefig(FIGURES_DIR / filename, dpi=300, facecolor=fig.get_facecolor())


# ==================================================
# 1. FÖRSÄLJNING PER PRODUKTKATEGORI
# ==================================================

def plot_category_sales(df_category):
    """
    Visualiserar total försäljning per produktkategori
    i ett horisontellt stapeldiagram.

    Parametrar:
        df_category: DataFrame med produktkategorier
        och total försäljning.
    """

    # Färgpalett – Elegant Plum
    colors = ["#63465F", "#92728E", "#B99BB5", "#D5C0D2"]

    # Skapar diagrammet
    fig, ax = plt.subplots(figsize=(8, 4), dpi=120)

    fig.patch.set_facecolor("#FFFFFF")
    ax.set_facecolor("#FFFFFF")

    # Huvudrubrik och underrubrik
    fig.text(
        0.06, 0.94,
        "Försäljning per produktkategori",
        fontsize=18,
        fontweight="bold",
        color="#493348"
    )

    fig.text(
        0.06, 0.88,
        "AdventureWorks · Maj 2022 – juni 2025",
        fontsize=11,
        color="#808080"
    )

    # Vertikal färgmarkering
    fig.add_artist(Rectangle(
        (0.035, 0.865), 0.007, 0.115,
        transform=fig.transFigure,
        color="#92728E"
    ))

    # Omvandlar försäljningsbeloppen till miljoner
    sales_millions = df_category["TotalSales"] / 1_000_000

    # Horisontellt stapeldiagram
    bars = ax.barh(
        df_category["Category"],
        sales_millions,
        color=colors,
        height=0.6
    )

    ax.invert_yaxis()

    # Visar försäljningsbelopp med svenska decimaltecken
    labels = [
        f"{value:.2f}".replace(".", ",")
        for value in sales_millions
    ]

    ax.bar_label(
        bars,
        labels=labels,
        padding=8,
        fontsize=11,
        fontweight="bold",
        color="#493348"
    )

    # Anpassar axlarna
    ax.set_xlabel(
        "Försäljning (miljoner)",
        fontsize=11,
        color="#493348"
    )

    ax.tick_params(
        axis="both",
        labelsize=11,
        length=0,
        colors="#493348"
    )

    # Stödlinjer
    ax.grid(
        axis="x",
        color="#B5A6B3",
        alpha=0.8,
        linewidth=0.9
    )

    ax.set_axisbelow(True)
    ax.margins(x=0.18)

    # Tar bort kantlinjer
    for spine in ax.spines.values():
        spine.set_visible(False)

    # Anpassar marginalerna
    fig.subplots_adjust(
        left=0.17,
        right=0.95,
        top=0.78,
        bottom=0.14
    )

    save_figure(fig, "category_sales.png")
    plt.show()


# ==================================================
# 2. FÖRSÄLJNING PER KALENDERMÅNAD
# ==================================================

def plot_monthly_sales(df_monthly):
    """
    Visualiserar försäljningens utveckling över tid
    i ett linjediagram och markerar månaderna med
    högst respektive lägst försäljning.

    Parametrar:
        df_monthly: DataFrame med år, månad
        och total försäljning.
    """

    # Förbereder kalendermånader i formatet YYYY-MM
    months = (
        df_monthly["OrderYear"].astype(str)
        + "-"
        + df_monthly["OrderMonth"].astype(str).str.zfill(2)
    )

    # Omvandlar försäljningsbeloppen till miljoner
    sales = df_monthly["TotalSales"] / 1_000_000
    x = range(len(months))

    # Färgpalett – Soft Sage
    dark_sage = "#536F65"
    soft_sage = "#83A398"
    light_sage = "#DCE8E1"
    grid_color = "#B5C4BD"
    background = "#FFFFFF"

    # Skapar diagrammet
    fig, ax = plt.subplots(figsize=(12, 4.8), dpi=110)

    fig.patch.set_facecolor(background)
    ax.set_facecolor(background)

    # Vertikal färgmarkering
    fig.add_artist(Rectangle(
        (0.008, 0.85),
        0.008,
        0.125,
        transform=fig.transFigure,
        color=soft_sage
    ))

    # Huvudrubrik
    fig.text(
        0.035, 0.94,
        "Försäljning per kalendermånad",
        fontsize=18,
        fontweight="bold",
        color=dark_sage
    )

    # Underrubrik
    fig.text(
        0.035, 0.875,
        "AdventureWorks · Maj 2022 – juni 2025",
        fontsize=11,
        color="#808080"
    )

    # Linjediagram
    ax.plot(
        x,
        sales,
        color=dark_sage,
        linewidth=2.3,
        marker="o",
        markersize=4.5,
        markerfacecolor=soft_sage,
        markeredgecolor=dark_sage
    )

    # Mjuk färg under linjen
    ax.fill_between(
        x,
        sales,
        color=light_sage,
        alpha=0.55
    )

    # Identifierar högsta och lägsta försäljningen
    max_index = sales.to_numpy().argmax()
    min_index = sales.to_numpy().argmin()

    # Markerar högsta och lägsta punkten
    ax.scatter(
        [max_index, min_index],
        [sales.iloc[max_index], sales.iloc[min_index]],
        color=dark_sage,
        s=85,
        edgecolor="white",
        linewidth=1.5,
        zorder=5
    )

    # Textmarkering för högsta försäljningen
    ax.annotate(
        f"Högsta: {sales.iloc[max_index]:.2f} milj.\n"
        f"{months.iloc[max_index]}".replace(".", ","),
        xy=(max_index, sales.iloc[max_index]),
        xytext=(0, 25),
        textcoords="offset points",
        ha="center",
        fontsize=10,
        fontweight="bold",
        color=dark_sage,
        arrowprops=dict(
            arrowstyle="-",
            color=dark_sage,
            linewidth=1
        )
    )

    # Textmarkering för lägsta försäljningen
    ax.annotate(
        f"Lägsta: {sales.iloc[min_index]:.2f} milj.\n"
        f"{months.iloc[min_index]}".replace(".", ","),
        xy=(min_index, sales.iloc[min_index]),
        xytext=(-45, 35),
        textcoords="offset points",
        ha="right",
        fontsize=10,
        fontweight="bold",
        color=dark_sage,
        arrowprops=dict(
            arrowstyle="-",
            color=dark_sage,
            linewidth=1
        )
    )

    # Axelrubriker
    ax.set_xlabel(
        "Kalendermånad",
        fontsize=11,
        color=dark_sage
    )

    ax.set_ylabel(
        "Försäljning (miljoner)",
        fontsize=11,
        color=dark_sage
    )

    # Visar samtliga kalendermånader
    ax.set_xticks(list(x))
    ax.set_xticklabels(
        months,
        rotation=90,
        fontsize=9
    )

    ax.tick_params(
        axis="both",
        colors=dark_sage,
        length=0
    )

    # Horisontella stödlinjer
    ax.grid(
        axis="y",
        color=grid_color,
        alpha=0.9,
        linewidth=0.9
    )

    # Vertikala stödlinjer
    ax.grid(
        axis="x",
        color=grid_color,
        alpha=0.45,
        linewidth=0.6
    )

    ax.set_axisbelow(True)

    # Anpassar axlarna
    ax.set_ylim(0, sales.max() * 1.25)
    ax.margins(x=0.05)

    # Tar bort kantlinjer
    for spine in ax.spines.values():
        spine.set_visible(False)

    # Anpassar marginalerna
    fig.subplots_adjust(
        left=0.065,
        right=0.96,
        top=0.78,
        bottom=0.26
    )

    save_figure(fig, "monthly_sales.png")
    plt.show()

# ==================================================
# 3. FÖRSÄLJNING OCH UNIKA KUNDER PER REGION
# ==================================================

def plot_regional_sales(df_region):
    """
    Visualiserar total försäljning och antal unika
    kunder per region i två horisontella stapeldiagram.

    Parametrar:
        df_region: DataFrame med regioner, total
        försäljning och antal unika kunder.
    """

    # Färgpalett – Dusty Coral
    dark_coral = "#A45D53"
    coral = "#C97D70"
    light_coral = "#DFA69A"
    text_color = "#65443E"

    # Gemensam funktion för båda regiondiagrammen
    def plot_region(values, title, xlabel, decimals, filename):
        """
        Skapar ett horisontellt stapeldiagram med
        gemensam design och markerar högsta värdet.
        """

        fig, ax = plt.subplots(figsize=(8, 5), dpi=120)

        fig.patch.set_facecolor("#FFFFFF")
        ax.set_facecolor("#FFFFFF")

        # Huvudrubrik
        fig.text(
            0.06, 0.94,
            title,
            fontsize=18,
            fontweight="bold",
            color=dark_coral
        )

        # Underrubrik
        fig.text(
            0.06, 0.88,
            "AdventureWorks · Maj 2022 – juni 2025",
            fontsize=11,
            color="#808080"
        )

        # Vertikal färgmarkering
        fig.add_artist(Rectangle(
            (0.035, 0.865), 0.007, 0.115,
            transform=fig.transFigure,
            color=coral
        ))

        # Markerar regionen med högst värde
        colors = [
            dark_coral if value == values.max() else light_coral
            for value in values
        ]

        # Horisontellt stapeldiagram
        bars = ax.barh(
            df_region["Region"],
            values,
            color=colors,
            height=0.65
        )

        ax.invert_yaxis()

        # Svensk talformatering
        labels = [
            f"{value:,.{decimals}f}"
            .replace(",", " ")
            .replace(".", ",")
            for value in values
        ]

        ax.bar_label(
            bars,
            labels=labels,
            padding=6,
            fontsize=10,
            fontweight="bold",
            color=text_color
        )

        # Anpassar axlarna
        ax.set_xlabel(
            xlabel,
            fontsize=11,
            color=text_color
        )

        ax.tick_params(
            axis="both",
            labelsize=10,
            length=0,
            colors=text_color
        )

        # Stödlinjer
        ax.grid(
            axis="x",
            color="#C4B2AD",
            alpha=0.8,
            linewidth=0.9
        )

        ax.set_axisbelow(True)
        ax.margins(x=0.22)

        # Tar bort kantlinjer
        for spine in ax.spines.values():
            spine.set_visible(False)

        # Anpassar marginalerna
        fig.subplots_adjust(
            left=0.22,
            right=0.95,
            top=0.78,
            bottom=0.12
        )

        save_figure(fig, filename)
        plt.show()

    # Diagram 1 – Total försäljning
    plot_region(
        df_region["TotalSales"] / 1_000_000,
        "Försäljning per region",
        "Försäljning (miljoner)",
        2,
        "regional_sales.png"
    )

    # Diagram 2 – Unika kunder
    plot_region(
        df_region["UniqueCustomers"],
        "Unika kunder per region",
        "Antal unika kunder",
        0,
        "regional_customers.png"
    )


# ==================================================
# 4. DATABASSTRUKTUR
# ==================================================

def plot_database_structure():
    """Visualiserar tabellrelationer och relevanta PK och FK."""

    plum = "#63465F"
    sage = "#607C70"
    coral = "#A45D53"
    text_color = "#493348"
    line_color = "#A18B9D"

    fig, ax = plt.subplots(figsize=(9, 6), dpi=120)
    fig.patch.set_facecolor("#FFFFFF")
    ax.set_xlim(0, 12)
    ax.set_ylim(0, 10)
    ax.axis("off")

    # Samma rubrikdesign som övriga diagram
    fig.text(0.06, 0.94, "Databasstruktur", fontsize=18,
             fontweight="bold", color=text_color)
    fig.text(0.06, 0.89, "AdventureWorks2025 · Försäljningsanalys",
             fontsize=11, color="#808080")
    fig.add_artist(Rectangle(
        (0.035, 0.875), 0.007, 0.10,
        transform=fig.transFigure, color="#92728E"
    ))

    def draw_table(x, y, name, pk, fk, color):
        width, height = 4.8, 1.65
        ax.add_patch(Rectangle((x, y), width, height,
                               facecolor=color, edgecolor="none"))
        ax.text(x + width / 2, y + 1.25, name,
                ha="center", va="center", fontsize=11,
                fontweight="bold", color="white")
        ax.text(x + width / 2, y + 0.80, f"PK: {pk}",
                ha="center", va="center", fontsize=8.5, color="white")
        if fk:
            ax.text(x + width / 2, y + 0.35, f"FK: {fk}",
                    ha="center", va="center", fontsize=8.5, color="white")

    def draw_relation(x1, y1, x2, y2):
        middle_y = (y1 + y2) / 2
        ax.plot([x1, x1, x2, x2], [y1, middle_y, middle_y, y2],
                color=line_color, linewidth=1.5)
        ax.text(x1 + 0.18, y1 - 0.22, "1", fontsize=9, color=text_color)
        ax.text(x2 + 0.18, y2 + 0.15, "N", fontsize=9, color=text_color)

    # Produktstruktur
    draw_table(0.5, 8.0, "ProductCategory", "ProductCategoryID", None, plum)
    draw_table(0.5, 5.5, "ProductSubcategory", "ProductSubcategoryID",
               "ProductCategoryID", plum)
    draw_table(0.5, 3.0, "Product", "ProductID", "ProductSubcategoryID", plum)

    # Order och region
    draw_table(6.7, 5.5, "SalesTerritory", "TerritoryID", None, sage)
    draw_table(6.7, 3.0, "SalesOrderHeader", "SalesOrderID", "TerritoryID", sage)

    # Försäljningsdata
    draw_table(3.6, 0.2, "SalesOrderDetail", "SalesOrderID + SalesOrderDetailID",
               "SalesOrderID, ProductID", coral)

    # Relationer
    draw_relation(2.9, 8.0, 2.9, 7.15)
    draw_relation(2.9, 5.5, 2.9, 4.65)
    draw_relation(9.1, 5.5, 9.1, 4.65)
    draw_relation(2.9, 3.0, 4.8, 1.85)
    draw_relation(9.1, 3.0, 7.2, 1.85)

    fig.text(0.5, 0.035,
             "PK = Primärnyckel    |    FK = Främmande nyckel"
             "    |    1 = En    |    N = Många",
             ha="center", fontsize=9, color="#808080")
    fig.subplots_adjust(left=0.035, right=0.965, top=0.84, bottom=0.09)
    save_figure(fig, "database_structure.png")
    plt.show()
"""
Visualisering av försäljningsdata från AdventureWorks.

Modulen innehåller återanvändbara diagramfunktioner som
separerar visualisering och design från analyslogiken
i projektets Jupyter Notebook.
"""

from pathlib import Path

import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle


# Sparar diagram i projektets figures-mapp
FIGURES_DIR = Path(__file__).resolve().parent.parent / "figures"


def save_figure(fig, filename):
    """Sparar diagrammet som PNG med 300 DPI."""
    FIGURES_DIR.mkdir(parents=True, exist_ok=True)
    fig.savefig(FIGURES_DIR / filename, dpi=300, facecolor=fig.get_facecolor())


# ==================================================
# 1. FÖRSÄLJNING PER PRODUKTKATEGORI
# ==================================================

def plot_category_sales(df_category):
    """
    Visualiserar total försäljning per produktkategori
    i ett horisontellt stapeldiagram.

    Parametrar:
        df_category: DataFrame med produktkategorier
        och total försäljning.
    """

    # Färgpalett – Elegant Plum
    colors = ["#63465F", "#92728E", "#B99BB5", "#D5C0D2"]

    # Skapar diagrammet
    fig, ax = plt.subplots(figsize=(8, 4), dpi=120)

    fig.patch.set_facecolor("#FFFFFF")
    ax.set_facecolor("#FFFFFF")

    # Huvudrubrik och underrubrik
    fig.text(
        0.06, 0.94,
        "Försäljning per produktkategori",
        fontsize=18,
        fontweight="bold",
        color="#493348"
    )

    fig.text(
        0.06, 0.88,
        "AdventureWorks · Maj 2022 – juni 2025",
        fontsize=11,
        color="#808080"
    )

    # Vertikal färgmarkering
    fig.add_artist(Rectangle(
        (0.035, 0.865), 0.007, 0.115,
        transform=fig.transFigure,
        color="#92728E"
    ))

    # Omvandlar försäljningsbeloppen till miljoner
    sales_millions = df_category["TotalSales"] / 1_000_000

    # Horisontellt stapeldiagram
    bars = ax.barh(
        df_category["Category"],
        sales_millions,
        color=colors,
        height=0.6
    )

    ax.invert_yaxis()

    # Visar försäljningsbelopp med svenska decimaltecken
    labels = [
        f"{value:.2f}".replace(".", ",")
        for value in sales_millions
    ]

    ax.bar_label(
        bars,
        labels=labels,
        padding=8,
        fontsize=11,
        fontweight="bold",
        color="#493348"
    )

    # Anpassar axlarna
    ax.set_xlabel(
        "Försäljning (miljoner)",
        fontsize=11,
        color="#493348"
    )

    ax.tick_params(
        axis="both",
        labelsize=11,
        length=0,
        colors="#493348"
    )

    # Stödlinjer
    ax.grid(
        axis="x",
        color="#B5A6B3",
        alpha=0.8,
        linewidth=0.9
    )

    ax.set_axisbelow(True)
    ax.margins(x=0.18)

    # Tar bort kantlinjer
    for spine in ax.spines.values():
        spine.set_visible(False)

    # Anpassar marginalerna
    fig.subplots_adjust(
        left=0.17,
        right=0.95,
        top=0.78,
        bottom=0.14
    )

    save_figure(fig, "category_sales.png")
    plt.show()


# ==================================================
# 2. FÖRSÄLJNING PER KALENDERMÅNAD
# ==================================================

def plot_monthly_sales(df_monthly):
    """
    Visualiserar försäljningens utveckling över tid
    i ett linjediagram och markerar månaderna med
    högst respektive lägst försäljning.

    Parametrar:
        df_monthly: DataFrame med år, månad
        och total försäljning.
    """

    # Förbereder kalendermånader i formatet YYYY-MM
    months = (
        df_monthly["OrderYear"].astype(str)
        + "-"
        + df_monthly["OrderMonth"].astype(str).str.zfill(2)
    )

    # Omvandlar försäljningsbeloppen till miljoner
    sales = df_monthly["TotalSales"] / 1_000_000
    x = range(len(months))

    # Färgpalett – Soft Sage
    dark_sage = "#536F65"
    soft_sage = "#83A398"
    light_sage = "#DCE8E1"
    grid_color = "#B5C4BD"
    background = "#FFFFFF"

    # Skapar diagrammet
    fig, ax = plt.subplots(figsize=(12, 4.8), dpi=110)

    fig.patch.set_facecolor(background)
    ax.set_facecolor(background)

    # Vertikal färgmarkering
    fig.add_artist(Rectangle(
        (0.008, 0.85),
        0.008,
        0.125,
        transform=fig.transFigure,
        color=soft_sage
    ))

    # Huvudrubrik
    fig.text(
        0.035, 0.94,
        "Försäljning per kalendermånad",
        fontsize=18,
        fontweight="bold",
        color=dark_sage
    )

    # Underrubrik
    fig.text(
        0.035, 0.875,
        "AdventureWorks · Maj 2022 – juni 2025",
        fontsize=11,
        color="#808080"
    )

    # Linjediagram
    ax.plot(
        x,
        sales,
        color=dark_sage,
        linewidth=2.3,
        marker="o",
        markersize=4.5,
        markerfacecolor=soft_sage,
        markeredgecolor=dark_sage
    )

    # Mjuk färg under linjen
    ax.fill_between(
        x,
        sales,
        color=light_sage,
        alpha=0.55
    )

    # Identifierar högsta och lägsta försäljningen
    max_index = sales.to_numpy().argmax()
    min_index = sales.to_numpy().argmin()

    # Markerar högsta och lägsta punkten
    ax.scatter(
        [max_index, min_index],
        [sales.iloc[max_index], sales.iloc[min_index]],
        color=dark_sage,
        s=85,
        edgecolor="white",
        linewidth=1.5,
        zorder=5
    )

    # Textmarkering för högsta försäljningen
    ax.annotate(
        f"Högsta: {sales.iloc[max_index]:.2f} milj.\n"
        f"{months.iloc[max_index]}".replace(".", ","),
        xy=(max_index, sales.iloc[max_index]),
        xytext=(0, 25),
        textcoords="offset points",
        ha="center",
        fontsize=10,
        fontweight="bold",
        color=dark_sage,
        arrowprops=dict(
            arrowstyle="-",
            color=dark_sage,
            linewidth=1
        )
    )

    # Textmarkering för lägsta försäljningen
    ax.annotate(
        f"Lägsta: {sales.iloc[min_index]:.2f} milj.\n"
        f"{months.iloc[min_index]}".replace(".", ","),
        xy=(min_index, sales.iloc[min_index]),
        xytext=(-45, 35),
        textcoords="offset points",
        ha="right",
        fontsize=10,
        fontweight="bold",
        color=dark_sage,
        arrowprops=dict(
            arrowstyle="-",
            color=dark_sage,
            linewidth=1
        )
    )

    # Axelrubriker
    ax.set_xlabel(
        "Kalendermånad",
        fontsize=11,
        color=dark_sage
    )

    ax.set_ylabel(
        "Försäljning (miljoner)",
        fontsize=11,
        color=dark_sage
    )

    # Visar samtliga kalendermånader
    ax.set_xticks(list(x))
    ax.set_xticklabels(
        months,
        rotation=90,
        fontsize=9
    )

    ax.tick_params(
        axis="both",
        colors=dark_sage,
        length=0
    )

    # Horisontella stödlinjer
    ax.grid(
        axis="y",
        color=grid_color,
        alpha=0.9,
        linewidth=0.9
    )

    # Vertikala stödlinjer
    ax.grid(
        axis="x",
        color=grid_color,
        alpha=0.45,
        linewidth=0.6
    )

    ax.set_axisbelow(True)

    # Anpassar axlarna
    ax.set_ylim(0, sales.max() * 1.25)
    ax.margins(x=0.05)

    # Tar bort kantlinjer
    for spine in ax.spines.values():
        spine.set_visible(False)

    # Anpassar marginalerna
    fig.subplots_adjust(
        left=0.065,
        right=0.96,
        top=0.78,
        bottom=0.26
    )

    save_figure(fig, "monthly_sales.png")
    plt.show()

# ==================================================
# 3. FÖRSÄLJNING OCH UNIKA KUNDER PER REGION
# ==================================================

def plot_regional_sales(df_region):
    """
    Visualiserar total försäljning och antal unika
    kunder per region i två horisontella stapeldiagram.

    Parametrar:
        df_region: DataFrame med regioner, total
        försäljning och antal unika kunder.
    """

    # Färgpalett – Dusty Coral
    dark_coral = "#A45D53"
    coral = "#C97D70"
    light_coral = "#DFA69A"
    text_color = "#65443E"

    # Gemensam funktion för båda regiondiagrammen
    def plot_region(values, title, xlabel, decimals, filename):
        """
        Skapar ett horisontellt stapeldiagram med
        gemensam design och markerar högsta värdet.
        """

        fig, ax = plt.subplots(figsize=(8, 5), dpi=120)

        fig.patch.set_facecolor("#FFFFFF")
        ax.set_facecolor("#FFFFFF")

        # Huvudrubrik
        fig.text(
            0.06, 0.94,
            title,
            fontsize=18,
            fontweight="bold",
            color=dark_coral
        )

        # Underrubrik
        fig.text(
            0.06, 0.88,
            "AdventureWorks · Maj 2022 – juni 2025",
            fontsize=11,
            color="#808080"
        )

        # Vertikal färgmarkering
        fig.add_artist(Rectangle(
            (0.035, 0.865), 0.007, 0.115,
            transform=fig.transFigure,
            color=coral
        ))

        # Markerar regionen med högst värde
        colors = [
            dark_coral if value == values.max() else light_coral
            for value in values
        ]

        # Horisontellt stapeldiagram
        bars = ax.barh(
            df_region["Region"],
            values,
            color=colors,
            height=0.65
        )

        ax.invert_yaxis()

        # Svensk talformatering
        labels = [
            f"{value:,.{decimals}f}"
            .replace(",", " ")
            .replace(".", ",")
            for value in values
        ]

        ax.bar_label(
            bars,
            labels=labels,
            padding=6,
            fontsize=10,
            fontweight="bold",
            color=text_color
        )

        # Anpassar axlarna
        ax.set_xlabel(
            xlabel,
            fontsize=11,
            color=text_color
        )

        ax.tick_params(
            axis="both",
            labelsize=10,
            length=0,
            colors=text_color
        )

        # Stödlinjer
        ax.grid(
            axis="x",
            color="#C4B2AD",
            alpha=0.8,
            linewidth=0.9
        )

        ax.set_axisbelow(True)
        ax.margins(x=0.22)

        # Tar bort kantlinjer
        for spine in ax.spines.values():
            spine.set_visible(False)

        # Anpassar marginalerna
        fig.subplots_adjust(
            left=0.22,
            right=0.95,
            top=0.78,
            bottom=0.12
        )

        save_figure(fig, filename)
        plt.show()

    # Diagram 1 – Total försäljning
    plot_region(
        df_region["TotalSales"] / 1_000_000,
        "Försäljning per region",
        "Försäljning (miljoner)",
        2,
        "regional_sales.png"
    )

    # Diagram 2 – Unika kunder
    plot_region(
        df_region["UniqueCustomers"],
        "Unika kunder per region",
        "Antal unika kunder",
        0,
        "regional_customers.png"
    )


# ==================================================
# 4. DATABASSTRUKTUR
# ==================================================

def plot_database_structure():
    """Visualiserar tabellrelationer och relevanta PK och FK."""

    plum = "#63465F"
    sage = "#607C70"
    coral = "#A45D53"
    text_color = "#493348"
    line_color = "#A18B9D"

    fig, ax = plt.subplots(figsize=(9, 6), dpi=120)
    fig.patch.set_facecolor("#FFFFFF")
    ax.set_xlim(0, 12)
    ax.set_ylim(0, 10)
    ax.axis("off")

    # Samma rubrikdesign som övriga diagram
    fig.text(0.06, 0.94, "Databasstruktur", fontsize=18,
             fontweight="bold", color=text_color)
    fig.text(0.06, 0.89, "AdventureWorks2025 · Försäljningsanalys",
             fontsize=11, color="#808080")
    fig.add_artist(Rectangle(
        (0.035, 0.875), 0.007, 0.10,
        transform=fig.transFigure, color="#92728E"
    ))

    def draw_table(x, y, name, pk, fk, color):
        width, height = 4.8, 1.65
        ax.add_patch(Rectangle((x, y), width, height,
                               facecolor=color, edgecolor="none"))
        ax.text(x + width / 2, y + 1.25, name,
                ha="center", va="center", fontsize=11,
                fontweight="bold", color="white")
        ax.text(x + width / 2, y + 0.80, f"PK: {pk}",
                ha="center", va="center", fontsize=8.5, color="white")
        if fk:
            ax.text(x + width / 2, y + 0.35, f"FK: {fk}",
                    ha="center", va="center", fontsize=8.5, color="white")

    def draw_relation(x1, y1, x2, y2):
        middle_y = (y1 + y2) / 2
        ax.plot([x1, x1, x2, x2], [y1, middle_y, middle_y, y2],
                color=line_color, linewidth=1.5)
        ax.text(x1 + 0.18, y1 - 0.22, "1", fontsize=9, color=text_color)
        ax.text(x2 + 0.18, y2 + 0.15, "N", fontsize=9, color=text_color)

    # Produktstruktur
    draw_table(0.5, 8.0, "ProductCategory", "ProductCategoryID", None, plum)
    draw_table(0.5, 5.5, "ProductSubcategory", "ProductSubcategoryID",
               "ProductCategoryID", plum)
    draw_table(0.5, 3.0, "Product", "ProductID", "ProductSubcategoryID", plum)

    # Order och region
    draw_table(6.7, 5.5, "SalesTerritory", "TerritoryID", None, sage)
    draw_table(6.7, 3.0, "SalesOrderHeader", "SalesOrderID", "TerritoryID", sage)

    # Försäljningsdata
    draw_table(3.6, 0.2, "SalesOrderDetail", "SalesOrderID + SalesOrderDetailID",
               "SalesOrderID, ProductID", coral)

    # Relationer
    draw_relation(2.9, 8.0, 2.9, 7.15)
    draw_relation(2.9, 5.5, 2.9, 4.65)
    draw_relation(9.1, 5.5, 9.1, 4.65)
    draw_relation(2.9, 3.0, 4.8, 1.85)
    draw_relation(9.1, 3.0, 7.2, 1.85)

    fig.text(0.5, 0.035,
             "PK = Primärnyckel    |    FK = Främmande nyckel"
             "    |    1 = En    |    N = Många",
             ha="center", fontsize=9, color="#808080")
    fig.subplots_adjust(left=0.035, right=0.965, top=0.84, bottom=0.09)
    save_figure(fig, "database_structure.png")
    plt.show()