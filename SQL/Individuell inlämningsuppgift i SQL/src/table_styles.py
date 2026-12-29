"""
Gemensam tabellformatering för AdventureWorks.

Modulen ger rapportens resultattabeller ett enhetligt
utseende med svensk talformatering och färgpaletten
Elegant Plum.

Formateringen påverkar endast presentationen och
förändrar inte underliggande data.
"""


def style_table(df, formats=None):
    """
    Formaterar en DataFrame för presentation i notebooken.

    Parametrar:
        df: DataFrame som ska presenteras.
        formats: Valfri formatering av numeriska kolumner.

    Returnerar:
        En formaterad Pandas Styler.
    """

    return (
        df.style
        .format(formats, thousands=" ", decimal=",")
        .hide(axis="index")
        .set_table_styles([
            # Kolumnrubriker
            {
                "selector": "th",
                "props": [
                    ("background-color", "#63465F"),
                    ("color", "#FFFFFF"),
                    ("padding", "12px 16px"),
                    ("font-weight", "bold")
                ]
            },
            # Tabellceller
            {
                "selector": "td",
                "props": [
                    ("padding", "10px 16px"),
                    ("color", "#493348"),
                    ("border-bottom", "1px solid #E0D4DF"),
                    ("text-align", "right")
                ]
            },
            # Vänsterjusterar första kolumnen
            {
                "selector": "td:first-child",
                "props": [("text-align", "left")]
            },
            # Färg på udda tabellrader
            {
                "selector": "tbody tr:nth-child(odd)",
                "props": [("background-color", "#F1E8F0")]
            },
            # Färg på jämna tabellrader
            {
                "selector": "tbody tr:nth-child(even)",
                "props": [("background-color", "#FCF8FC")]
            }
        ])
    )