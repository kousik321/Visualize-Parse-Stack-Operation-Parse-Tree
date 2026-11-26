

import streamlit as st
import html

from parser import Parser
from parse_tree import generate_dot


# Page configuration
st.set_page_config(
    page_title="Parse Stack Visualizer",
    page_icon="🌳",
    layout="wide"
)


# Application heading
st.title("🌳 Parse Stack Operation & Parse Tree")

st.markdown(
    "### Compiler Design Project"
)

st.write(
    "An interactive LL(1) Predictive Parser "
    "with Stack Operations and Parse Tree Visualization."
)

st.divider()


# Sidebar information
st.sidebar.title("Project Information")

st.sidebar.write("**Subject:** Compiler Design")
st.sidebar.write("**Algorithm:** LL(1) Predictive Parsing")

st.sidebar.subheader("Grammar Rules")

st.sidebar.code(
    """
E  -> T E'
E' -> + T E' | ε
T  -> F T'
T' -> * F T' | ε
F  -> ( E ) | id
    """
)

st.sidebar.info(
    "This project demonstrates parsing "
    "using a stack and syntax tree."
)


# Expression input
st.subheader("1. Enter Your Expression")

expression = st.text_input(
    "Enter a mathematical expression:",
    placeholder="Example: a+b*c"
)

st.caption(
    "Supported: identifiers, numbers, +, *, and parentheses."
)

# Example expressions
st.write("**Try an example:**")

col1, col2, col3 = st.columns(3)

with col1:
    if st.button("a+b*c"):
        expression = "a+b*c"

with col2:
    if st.button("(a+b)*c"):
        expression = "(a+b)*c"

with col3:
    if st.button("x*y+z"):
        expression = "x*y+z"


# Parse button
if st.button("🚀 Visualize Parsing", type="primary"):

    if not expression.strip():

        st.warning("Please enter an expression.")

    else:

        parser = Parser(expression)

        accepted, steps, tree, error = parser.parse()

        st.divider()

        # Result
        st.subheader("2. Parsing Result")

        if accepted:

            st.success("Expression Accepted Successfully!")

        else:

            st.error("Expression Rejected!")

            if error:
                st.warning(f"Reason: {error}")


        # Stack operations
        st.subheader("3. Parse Stack Operations")

        st.write(
            "The following table displays each parsing "
            "step, current stack, remaining input and action."
        )

        # Build table without Pandas
        headers = ["Step", "Stack", "Input", "Action"]

        table_html = """
        <div style="overflow-x:auto;">
        <table style="
            width:100%;
            border-collapse:collapse;
            text-align:left;
            font-size:14px;
        ">
        <thead>
        <tr>
        """

        for header in headers:
            table_html += (
                '<th style="padding:10px;'
                'border:1px solid #888;'
                'background-color:#24476B;'
                'color:white;">'
                + html.escape(header)
                + "</th>"
            )

        table_html += "</tr></thead><tbody>"

        for step in steps:

            table_html += "<tr>"

            for key in headers:

                value = step[key]

                table_html += (
                    '<td style="padding:10px;'
                    'border:1px solid #888;">'
                    + html.escape(str(value))
                    + "</td>"
                )

            table_html += "</tr>"

        table_html += "</tbody></table></div>"

        st.markdown(
            table_html,
            unsafe_allow_html=True
        )


        # Parse tree
        if accepted:

            st.divider()

            st.subheader("4. Generated Parse Tree")

            st.write(
                "The tree represents the grammatical "
                "structure of the entered expression."
            )

            dot_code = generate_dot(tree)

            st.graphviz_chart(
                dot_code,
                use_container_width=True
            )

            st.success(
                "Parsing and Parse Tree Generation Completed!"
            )


# Footer
st.divider()

st.markdown(
    "<center>Compiler Design Project | "
    "Python & Streamlit</center>",
    unsafe_allow_html=True
)
