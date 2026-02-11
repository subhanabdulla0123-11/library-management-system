import streamlit as st
import requests
from datetime import datetime

API_URL = "http://app:8000/api"

st.set_page_config(page_title="Library Management System", layout="wide")

def login(email, password):
    response = requests.post(f"{API_URL}/auth/login", json={"email": email, "password": password})
    if response.status_code == 200:
        return response.json()
    return None

def register(email, password, full_name, role="Member"):
    response = requests.post(f"{API_URL}/auth/register", json={
        "email": email, "password": password, "full_name": full_name, "role": role
    })
    if response.status_code == 200:
        return response.json()
    return None

def get_headers():
    if "token" in st.session_state:
        return {"Authorization": f"Bearer {st.session_state.token}"}
    return {}

def admin_dashboard():
    st.title("Admin Dashboard")
    
    tab1, tab2, tab3 = st.tabs(["Books", "Categories", "Borrowed Books"])
    
    with tab1:
        st.subheader("Book Management")
        col1, col2 = st.columns([1, 2])
        
        with col1:
            st.write("### Add New Book")
            with st.form("add_book"):
                title = st.text_input("Title")
                author = st.text_input("Author")
                isbn = st.text_input("ISBN")
                
                categories_response = requests.get(f"{API_URL}/categories", headers=get_headers())
                categories = []
                if categories_response.status_code == 200:
                    categories = categories_response.json()
                
                category_options = {cat['name']: cat['id'] for cat in categories}
                selected_category = st.selectbox("Category", options=list(category_options.keys()) if category_options else ["No categories"])
                
                total_copies = st.number_input("Total Copies", min_value=1, value=1)
                
                if st.form_submit_button("Add Book"):
                    if category_options:
                        response = requests.post(f"{API_URL}/books", json={
                            "title": title,
                            "author": author,
                            "isbn": isbn,
                            "category_id": category_options[selected_category],
                            "total_copies": total_copies
                        }, headers=get_headers())
                        
                        if response.status_code == 201:
                            st.success("Book added successfully!")
                        else:
                            st.error(f"Failed to add book: {response.text}")
                    else:
                        st.error("Please create a category first")
        
        with col2:
            st.write("### Books List")
            search_query = st.text_input("Search by title or author")
            
            if search_query:
                response = requests.get(f"{API_URL}/books?search={search_query}", headers=get_headers())
            else:
                response = requests.get(f"{API_URL}/books", headers=get_headers())
            
            if response.status_code == 200:
                books = response.json()
                if books:
                    for book in books:
                        with st.expander(f"{book['title']} by {book['author']}"):
                            st.write(f"**ISBN:** {book['isbn']}")
                            st.write(f"**Total Copies:** {book['total_copies']}")
                            st.write(f"**Available:** {book['available_copies']}")
                            
                            col_a, col_b = st.columns(2)
                            with col_a:
                                if st.button("Delete", key=f"del_{book['id']}"):
                                    del_response = requests.delete(
                                        f"{API_URL}/books/{book['id']}", 
                                        headers=get_headers()
                                    )
                                    if del_response.status_code == 204:
                                        st.success("Book deleted!")
                                        st.rerun()
                else:
                    st.info("No books found")
    
    with tab2:
        st.subheader("Category Management")
        col1, col2 = st.columns([1, 2])
        
        with col1:
            st.write("### Create Category")
            with st.form("create_category"):
                cat_name = st.text_input("Category Name")
                cat_desc = st.text_area("Description")
                
                if st.form_submit_button("Create"):
                    response = requests.post(f"{API_URL}/categories", json={
                        "name": cat_name,
                        "description": cat_desc
                    }, headers=get_headers())
                    
                    if response.status_code == 201:
                        st.success("Category created!")
                    else:
                        st.error("Failed to create category")
        
        with col2:
            st.write("### Categories List")
            response = requests.get(f"{API_URL}/categories", headers=get_headers())
            if response.status_code == 200:
                categories = response.json()
                if categories:
                    for cat in categories:
                        with st.expander(cat['name']):
                            st.write(f"**Description:** {cat.get('description', 'N/A')}")
                            st.write(f"**Created:** {cat['created_at']}")
                else:
                    st.info("No categories found")
    
    with tab3:
        st.subheader("All Borrowed Books")
        st.info("View all active borrows across all members")

def member_dashboard():
    st.title("Member Dashboard")
    
    tab1, tab2, tab3 = st.tabs(["Browse Books", "My Borrows", "My Fines"])
    
    with tab1:
        st.subheader("Available Books")
        
        col1, col2 = st.columns([2, 1])
        with col1:
            search = st.text_input("Search books")
        with col2:
            categories_response = requests.get(f"{API_URL}/categories", headers=get_headers())
            if categories_response.status_code == 200:
                categories = categories_response.json()
                category_options = {"All": None}
                category_options.update({cat['name']: cat['id'] for cat in categories})
                selected_cat = st.selectbox("Filter by category", options=list(category_options.keys()))
        
        if search:
            response = requests.get(f"{API_URL}/books?search={search}", headers=get_headers())
        elif selected_cat != "All":
            response = requests.get(
                f"{API_URL}/books?category_id={category_options[selected_cat]}", 
                headers=get_headers()
            )
        else:
            response = requests.get(f"{API_URL}/books", headers=get_headers())
        
        if response.status_code == 200:
            books = response.json()
            for book in books:
                col_a, col_b = st.columns([3, 1])
                with col_a:
                    st.write(f"**{book['title']}** by {book['author']}")
                    st.write(f"Available: {book['available_copies']}/{book['total_copies']}")
                with col_b:
                    if book['available_copies'] > 0:
                        if st.button("Borrow", key=f"borrow_{book['id']}"):
                            borrow_response = requests.post(
                                f"{API_URL}/borrows",
                                json={"book_id": book['id']},
                                headers=get_headers()
                            )
                            if borrow_response.status_code == 201:
                                st.success("Book borrowed successfully!")
                                st.rerun()
                            else:
                                st.error("Failed to borrow book")
                    else:
                        st.warning("Not available")
                st.divider()
    
    with tab2:
        st.subheader("My Borrowed Books")
        response = requests.get(f"{API_URL}/borrows/my-borrows", headers=get_headers())
        if response.status_code == 200:
            borrows = response.json()
            if borrows:
                for borrow in borrows:
                    with st.expander(f"Borrow ID: {borrow['id'][:8]}..."):
                        st.write(f"**Book ID:** {borrow['book_id']}")
                        st.write(f"**Borrowed:** {borrow['borrow_date']}")
                        st.write(f"**Due:** {borrow['due_date']}")
                        st.write(f"**Returned:** {borrow.get('return_date', 'Not yet')}")
                        
                        if not borrow['is_returned']:
                            if st.button("Return Book", key=f"return_{borrow['id']}"):
                                return_response = requests.post(
                                    f"{API_URL}/borrows/{borrow['id']}/return",
                                    headers=get_headers()
                                )
                                if return_response.status_code == 200:
                                    st.success("Book returned!")
                                    st.rerun()
            else:
                st.info("No borrowed books")
    
    with tab3:
        st.subheader("My Fines")
        st.info("View your fines for late returns")

def main():
    if "logged_in" not in st.session_state:
        st.session_state.logged_in = False
    
    if not st.session_state.logged_in:
        st.title("Library Management System")
        
        tab1, tab2 = st.tabs(["Login", "Register"])
        
        with tab1:
            with st.form("login_form"):
                email = st.text_input("Email")
                password = st.text_input("Password", type="password")
                submit = st.form_submit_button("Login")
                
                if submit:
                    result = login(email, password)
                    if result:
                        st.session_state.logged_in = True
                        st.session_state.token = result["access_token"]
                        st.session_state.email = email
                        st.success("Login successful!")
                        st.rerun()
                    else:
                        st.error("Invalid credentials")
        
        with tab2:
            with st.form("register_form"):
                reg_email = st.text_input("Email")
                reg_password = st.text_input("Password", type="password")
                reg_name = st.text_input("Full Name")
                reg_role = st.selectbox("Role", ["Member", "Admin"])
                reg_submit = st.form_submit_button("Register")
                
                if reg_submit:
                    result = register(reg_email, reg_password, reg_name, reg_role)
                    if result:
                        st.success("Registration successful! Please login.")
                    else:
                        st.error("Registration failed")
    else:
        st.sidebar.title("Navigation")
        st.sidebar.write(f"Logged in as: {st.session_state.email}")
        
        if st.sidebar.button("Logout"):
            st.session_state.logged_in = False
            st.session_state.token = None
            st.rerun()
        
        role = st.sidebar.radio("Dashboard", ["Admin", "Member"])
        
        if role == "Admin":
            admin_dashboard()
        else:
            member_dashboard()

if __name__ == "__main__":
    main()
