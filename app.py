import streamlit as st
import os
import sys

# ------------------- CONFIGURATION -------------------

# Current folder = app/
CURRENT_DIR = os.path.dirname(os.path.abspath(__file__))
PROJECT_ROOT = os.path.dirname(CURRENT_DIR)
sys.path.append(PROJECT_ROOT)

# ✔ Use your actual logo file path (Windows, raw string)
LOGO_PATH = r"C:\Users\Anne\Documents\AI MARKET BUDDY\app\logo.png.png"

from src.rules_engine import analyse_price, get_known_products

# ------------------- STREAMLIT PAGE SETTINGS -------------------

st.set_page_config(
    page_title="AI Market Buddy KE",
    page_icon=LOGO_PATH,      # Browser tab icon
    layout="centered"
)

# ------------------- BASIC THEME (CSS) -------------------

st.markdown(
    """
    <style>
        .stApp {
            background: radial-gradient(circle at top left, #ffedd5 0%, #e0f2fe 35%, #dcfce7 70%, #f8fafc 100%);
            font-family: "Segoe UI", system-ui, -apple-system, BlinkMacSystemFont, "Roboto", sans-serif;
        }
        h1 {
            color: #0f172a;
        }
        .subtitle {
            color: #4b5563;
            font-size: 0.95rem;
        }
        .custom-caption {
            font-size: 0.85rem;
            color: #4b5563;
            text-align: center;
            margin-top: 12px;
        }
    </style>
    """,
    unsafe_allow_html=True
)

# ---------------- PAGE 1: PRICE CHECKER ----------------
def show_price_checker():

    # ---------- HEADER WITH LOGO ----------
    col1, col2 = st.columns([1, 5])

    with col1:
        if os.path.exists(LOGO_PATH):
            st.image(LOGO_PATH, width=80)
        else:
            st.write("Logo not found at:")
            st.write(LOGO_PATH)

    with col2:
        st.markdown(
            "<h1>AI Market Buddy KE</h1>"
            "<p class='subtitle'><em>Colourful, AI-powered price awareness for Kenyan consumers</em></p>",
            unsafe_allow_html=True,
        )

    st.markdown("---")

    # ---------- PRICE CHECK FORM ----------
    st.subheader("🥦 Step 1 – Choose or type your product")

    known_products = get_known_products()
    col1, col2 = st.columns(2)

    with col1:
        selected_product = st.selectbox(
            "Pick from common items (optional)",
            ["(None – I will type manually)"] + known_products
        )

    with col2:
        typed_product = st.text_input(
            "Or type the product exactly as saved",
            placeholder="e.g., maize flour (2kg)"
        )

    # Decide final product name
    if selected_product != "(None – I will type manually)":
        product_name = selected_product
    else:
        product_name = typed_product

    st.subheader("💰 Step 2 – Enter the offered price (KES)")
    offered_price = st.number_input("Price you were given", min_value=0.0, step=1.0)

    if st.button("Check Price"):
        if not product_name.strip():
            st.warning("Please select or type a product name.")
        else:
            result = analyse_price(product_name, offered_price)

            if not result["found"]:
                st.error(result["title"])
                st.write(result["message"])
            else:
                st.subheader(result["title"])
                status = result["status"]

                if status == "fair":
                    st.success(result["message"])
                elif status in ("overpriced", "extreme_overprice"):
                    st.error(result["message"])
                elif status == "too_low_suspicious":
                    st.warning(result["message"])
                else:
                    st.info(result["message"])

                if result["recommended_min"] is not None:
                    st.write(
                        f"Typical Kenyan market range: "
                        f"**KES {result['recommended_min']} – {result['recommended_max']}**"
                    )

                st.caption(
                    "Note: These ranges are approximate and for educational use. "
                    "Always compare with at least one more trusted seller."
                )

    st.markdown("---")

    st.markdown(
        """
        👨‍👩‍👧 **Human story:**  
        Many Kenyan families budget carefully each month. Losing even a few hundred shillings
        to an unfair price can mean less food, less school fare, or less airtime for learning.
        This tool gives people more confidence when buying everyday essentials.
        """
    )


# ---------------- PAGE 2: ABOUT PROJECT ----------------
def show_about():
    st.title("📌 About AI Market Buddy KE")

    st.write(
        """
        **AI Market Buddy KE** is a simple, human-centred price checker built as an
        undergraduate **AI for Software Engineering** project.

        It helps Kenyan consumers decide whether a price is:
        - **Fair**  
        - **Overpriced**  
        - **Suspiciously low**  

        It focuses on:
        - Common food items  
        - Household utilities  
        - Electronics  
        - Construction materials  
        """
    )

    st.subheader("🎯 Link to SDG 1 – No Poverty")
    st.write(
        """
        This project supports **Sustainable Development Goal 1 – No Poverty** by:
        - Helping households avoid obvious price exploitation  
        - Encouraging informed decision-making when spending limited income  
        - Providing a foundation for tools that improve price transparency  
        """
    )


# ---------------- PAGE 3: HOW TO USE & FAQ ----------------
def show_how_to():
    st.title("📖 How to Use AI Market Buddy KE")

    st.write(
        """
        1. Go to the **Price Checker** page in the sidebar.  
        2. Select a product from the list or type its name as stored.  
        3. Enter the price you have been offered in KES.  
        4. Click **Check Price**.  
        5. Read the feedback and decide whether to accept, negotiate, or walk away.  
        """
    )

    st.subheader("❓ Frequently Asked Questions")

    with st.expander("Where do the prices come from?"):
        st.write(
            "From a manually curated JSON file (`price_baseline.json`) that stores "
            "typical Kenyan price ranges for common items."
        )

    with st.expander("Is this really Artificial Intelligence?"):
        st.write(
            "Yes. It is a **knowledge-based AI** or expert system. It uses rules over a price "
            "knowledge base instead of heavy machine learning models."
        )

    with st.expander("Can new products be added?"):
        st.write(
            "Yes. New products and updated price ranges can be added by editing the "
            "`price_baseline.json` file in the `data` folder."
        )


# ---------------- MAIN APP CONTROLLER ----------------
def main():

    # ---------- SIDEBAR ----------
    with st.sidebar:
        if os.path.exists(LOGO_PATH):
            st.image(LOGO_PATH, use_column_width=True)
        else:
            st.write("Logo not found at:")
            st.write(LOGO_PATH)

        st.markdown("## 🛒 AI Market Buddy KE")
        st.markdown("Smarter Buying for Everyday Kenyans")

        page = st.radio(
            "Navigate",
            ["Price Checker", "About Project", "How to Use & FAQ"]
        )

    # ---------- ROUTE TO PAGES ----------
    if page == "Price Checker":
        show_price_checker()
    elif page == "About Project":
        show_about()
    else:
        show_how_to()

    st.markdown(
        "<div class='custom-caption'>Built as a simple knowledge-based AI tool, aligned with SDG 1 – No Poverty.</div>",
        unsafe_allow_html=True,
    )


if __name__ == "__main__":
    main()
