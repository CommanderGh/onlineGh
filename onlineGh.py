import streamlit as st
import pandas as pd
import json
import os

# ------------------------------
# Fake database (can be replaced later with real DB)
# ------------------------------

PRODUCTS = [
    {"id": 1, "name": "iPhone 14", "price": 999, "stock": 5, "category": "Phones", "image": "📱"},
    {"id": 2, "name": "Samsung Galaxy S23", "price": 899, "stock": 7, "category": "Phones", "image": "📱"},
    {"id": 3, "name": "HP Laptop", "price": 1200, "stock": 4, "category": "Computers", "image": "💻"},
    {"id": 4, "name": "MacBook Pro", "price": 2000, "stock": 3, "category": "Computers", "image": "💻"},
    {"id": 5, "name": "Sony Headphones", "price": 199, "stock": 10, "category": "Accessories", "image": "🎧"},
    {"id": 6, "name": "Apple Watch", "price": 499, "stock": 6, "category": "Accessories", "image": "⌚"},
    {"id": 7, "name": "Nike Sneakers", "price": 150, "stock": 8, "category": "Fashion", "image": "👟"},
    {"id": 8, "name": "Adidas Hoodie", "price": 80, "stock": 12, "category": "Fashion", "image": "👕"},
    {"id": 9, "name": "Smart TV", "price": 1300, "stock": 2, "category": "Electronics", "image": "📺"},
    {"id": 10, "name": "Bluetooth Speaker", "price": 120, "stock": 9, "category": "Electronics", "image": "🔊"},
]

USERS = {"admin": {"password": "admin123", "role": "admin"}}


# ------------------------------
# Helper Functions
# ------------------------------

def load_products():
    return PRODUCTS


def add_to_cart(product):
    if "cart" not in st.session_state:
        st.session_state.cart = []
    st.session_state.cart.append(product)


def place_order():
    if "orders" not in st.session_state:
        st.session_state.orders = []
    if "cart" in st.session_state and st.session_state.cart:
        st.session_state.orders.append(st.session_state.cart.copy())
        st.session_state.cart = []
        return True
    return False


# ------------------------------
# Pages
# ------------------------------

def home_page():
    st.title("🏠 Welcome to CommanderGH Online Shopping")
    st.subheader("Browse our featured products!")

    products = load_products()[:4]  # first 4 featured
    cols = st.columns(4)
    for idx, product in enumerate(products):
        with cols[idx]:
            st.markdown(f"### {product['image']} {product['name']}")
            st.markdown(f"**${product['price']}**")
            if st.button("Add to Cart", key=f"home_{product['id']}"):
                add_to_cart(product)
                st.success(f"✅ {product['name']} added to cart")


def products_page():
    st.title("🛍️ All Products")

    products = load_products()

    # Filters
    col1, col2 = st.columns(2)
    with col1:
        categories = ["All"] + list(set([p["category"] for p in products]))
        selected_category = st.selectbox("Filter by Category", categories)
    with col2:
        sort_option = st.selectbox("Sort by", ["Price: Low to High", "Price: High to Low", "Name"])

    # Apply filters
    filtered = products
    if selected_category != "All":
        filtered = [p for p in products if p["category"] == selected_category]

    # Sorting
    if sort_option == "Price: Low to High":
        filtered.sort(key=lambda x: x["price"])
    elif sort_option == "Price: High to Low":
        filtered.sort(key=lambda x: x["price"], reverse=True)
    elif sort_option == "Name":
        filtered.sort(key=lambda x: x["name"])

    # Display
    cols = st.columns(4)
    for idx, product in enumerate(filtered):
        with cols[idx % 4]:
            st.markdown(f"### {product['image']} {product['name']}")
            st.markdown(f"**Category:** {product['category']}")
            st.markdown(f"**Price:** ${product['price']}")
            st.markdown(f"**Stock:** {product['stock']}")
            if st.button("Add to Cart", key=f"products_{product['id']}"):
                add_to_cart(product)
                st.success(f"✅ {product['name']} added to cart")


def cart_page():
    st.title("🛒 Your Cart")

    if "cart" not in st.session_state or not st.session_state.cart:
        st.info("Your cart is empty")
        return

    total = sum(p["price"] for p in st.session_state.cart)
    for idx, product in enumerate(st.session_state.cart):
        st.write(f"{product['image']} {product['name']} - ${product['price']}")

    st.write(f"### 💵 Total: ${total}")
    if st.button("Place Order"):
        if place_order():
            st.success("✅ Order placed successfully!")


def orders_page():
    st.title("📦 Your Orders")

    if "orders" not in st.session_state or not st.session_state.orders:
        st.info("No orders yet.")
        return

    for idx, order in enumerate(st.session_state.orders, start=1):
        st.write(f"### Order {idx}")
        for p in order:
            st.write(f"- {p['image']} {p['name']} (${p['price']})")


def reports_page():
    st.title("📊 Sales Reports")
    if "orders" not in st.session_state or not st.session_state.orders:
        st.info("No sales data yet.")
        return

    all_orders = [p for order in st.session_state.orders for p in order]
    df = pd.DataFrame(all_orders)
    report = df.groupby("name").size().reset_index(name="Times Ordered")
    st.dataframe(report)


def admin_page():
    st.title("🛠️ Admin Dashboard")
    st.write("👤 Logged in as Admin")

    st.subheader("All Registered Users")
    st.json(USERS)


# ------------------------------
# Authentication
# ------------------------------

def login_page():
    st.title("🔐 Login / Register")

    option = st.radio("Choose an option", ["Login", "Register"])

    if option == "Login":
        username = st.text_input("Username")
        password = st.text_input("Password", type="password")
        if st.button("Login"):
            if username in USERS and USERS[username]["password"] == password:
                st.session_state.logged_in = True
                st.session_state.username = username
                st.session_state.role = USERS[username]["role"]
                st.session_state.page = "Home"
                st.rerun()
            else:
                st.error("Invalid username or password")

    else:  # Register
        username = st.text_input("Choose a username")
        password = st.text_input("Choose a password", type="password")
        if st.button("Register"):
            if username in USERS:
                st.error("Username already exists")
            else:
                USERS[username] = {"password": password, "role": "customer"}
                st.success("✅ Registered successfully! Please login.")


# ------------------------------
# Main
# ------------------------------

def main():
    st.set_page_config(page_title="CommanderGH Online Shop", page_icon="🛒", layout="wide")

    if "logged_in" not in st.session_state:
        st.session_state.logged_in = False
        st.session_state.page = "Login"

    if not st.session_state.logged_in:
        login_page()
    else:
        # Sidebar navigation
        with st.sidebar:
            st.title("📌 Navigation")
            choice = st.radio(
                "Go to",
                ["Home", "Products", "Cart", "Orders", "Reports"] + (["Admin"] if st.session_state.role == "admin" else []),
                index=["Home", "Products", "Cart", "Orders", "Reports"].index(st.session_state.page) if st.session_state.page in ["Home", "Products", "Cart", "Orders", "Reports"] else 0
            )
            st.session_state.page = choice
            if st.button("🚪 Logout"):
                st.session_state.logged_in = False
                st.rerun()

        # Page rendering
        if st.session_state.page == "Home": home_page()
        elif st.session_state.page == "Products": products_page()
        elif st.session_state.page == "Cart": cart_page()
        elif st.session_state.page == "Orders": orders_page()
        elif st.session_state.page == "Reports": reports_page()
        elif st.session_state.page == "Admin": admin_page()


if __name__ == "__main__":
    main()
