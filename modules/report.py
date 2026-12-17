import streamlit as st
import pandas as pd
from io import BytesIO
from reportlab.lib.pagesizes import A4
from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle
)
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet


def show_report(df):

    st.header("📄 PDF Report Generation")

    if df is None or df.empty:
        st.warning("Dataset is empty.")
        return

    st.subheader("Report Preview")

    st.write("Total Records:", len(df))
    st.write("Total Columns:", len(df.columns))

    st.dataframe(df.head(10), use_container_width=True)

    if st.button("Generate PDF Report"):

        try:
            buffer = BytesIO()

            doc = SimpleDocTemplate(
                buffer,
                pagesize=A4
            )

            styles = getSampleStyleSheet()
            elements = []

            elements.append(
                Paragraph(
                    "AI Data Analyst Assistant Report",
                    styles["Title"]
                )
            )

            elements.append(Spacer(1, 20))

            elements.append(
                Paragraph(
                    f"Total Records: {len(df)}",
                    styles["Normal"]
                )
            )

            elements.append(
                Paragraph(
                    f"Total Columns: {len(df.columns)}",
                    styles["Normal"]
                )
            )

            elements.append(Spacer(1, 20))

            elements.append(
                Paragraph(
                    "Dataset Preview",
                    styles["Heading2"]
                )
            )

            preview = df.head(10).fillna("").astype(str)

            table_data = [
                preview.columns.tolist()
            ] + preview.values.tolist()

            table = Table(
                table_data,
                repeatRows=1
            )

            table.setStyle(
                TableStyle([
                    ("BACKGROUND", (0, 0), (-1, 0), colors.darkblue),
                    ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                    ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
                    ("FONTSIZE", (0, 0), (-1, -1), 7),
                    ("VALIGN", (0, 0), (-1, -1), "MIDDLE")
                ])
            )

            elements.append(table)

            elements.append(Spacer(1, 20))

            elements.append(
                Paragraph(
                    "Statistical Summary",
                    styles["Heading2"]
                )
            )

            numeric_df = df.select_dtypes(include="number")

            if not numeric_df.empty:

                summary = numeric_df.describe().round(2)
                summary_data = [
                    ["Statistic"] + summary.columns.tolist()
                ]

                for index, row in summary.iterrows():
                    summary_data.append(
                        [str(index)] + row.astype(str).tolist()
                    )

                summary_table = Table(
                    summary_data,
                    repeatRows=1
                )

                summary_table.setStyle(
                    TableStyle([
                        ("BACKGROUND", (0, 0), (-1, 0), colors.darkblue),
                        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                        ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
                        ("FONTSIZE", (0, 0), (-1, -1), 7)
                    ])
                )

                elements.append(summary_table)

            doc.build(elements)

            pdf_data = buffer.getvalue()

            st.success("PDF Report Generated Successfully!")

            st.download_button(
                "Download PDF Report",
                data=pdf_data,
                file_name="AI_Data_Analysis_Report.pdf",
                mime="application/pdf"
            )

        except Exception as e:
            st.error(f"PDF Generation Error: {e}")