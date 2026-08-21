import streamlit as st
from db import execute_query, get_conn
from auth import hash_password
from styles import render_card, render_badge
from datetime import date


# ─── PROFILE ─────────────────────────────────────────────
def show_profile():
    st.markdown("## 📝 Employee Profile")
    emp = st.session_state.user
    eid = emp["employee_id"]
    rows = execute_query("SELECT * FROM employee WHERE employee_id=%s", (eid,))
    if not rows:
        st.error("Profile not found.")
        return
    p = rows[0]
    html = f"""
    <p>📛 <b>Name:</b> {p['first_name']} {p['last_name']}</p>
    <p>📧 <b>Email:</b> {p['email']}</p>
    <p>📞 <b>Phone:</b> {p.get('phone') or 'N/A'}</p>
    <p>🏠 <b>Address:</b> {p.get('address') or 'N/A'}</p>
    <p>🆔 <b>Aadhaar:</b> {p.get('aadhaar') or 'N/A'}</p>
    <p>⚧ <b>Gender:</b> {p.get('gender') or 'N/A'}</p>
    <p>💰 <b>Salary:</b> ₹{p.get('salary') or 'N/A'}</p>
    <p>🔑 <b>Role:</b> {p['role']}</p>
    """
    st.markdown(render_card("Employee Info", html), unsafe_allow_html=True)

    with st.expander("✏️ Update Profile"):
        c1, c2 = st.columns(2)
        fn = c1.text_input("First Name", p["first_name"], key="ep_fn")
        ln = c2.text_input("Last Name", p["last_name"], key="ep_ln")
        addr = st.text_area("Address", p.get("address") or "", key="ep_addr")
        phone = st.text_input("Phone", p.get("phone") or "", key="ep_ph")
        gender = st.selectbox("Gender", ["male", "female", "non_binary"],
                              index=["male", "female", "non_binary"].index(p["gender"]) if p.get("gender") else 0,
                              key="ep_gen")
        if st.button("💾 Save", key="ep_save"):
            try:
                execute_query("""UPDATE employee SET first_name=%s, last_name=%s,
                    address=%s, phone=%s, gender=%s WHERE employee_id=%s""",
                    (fn, ln, addr or None, phone or None, gender, eid), fetch=False, commit=True)
                st.success("✅ Updated!")
                st.rerun()
            except Exception as e:
                st.error(f"Error: {e}")


# ─── TICKETS (ALL ROLES CAN RAISE) ──────────────────────
def show_raise_ticket(eid):
    with st.expander("➕ Raise New Ticket"):
        cat = st.selectbox("Category", ["user profile", "products", "cart", "orders", "other"], key="et_cat")
        title = st.text_input("Title", key="et_title")
        desc = st.text_area("Description", key="et_desc")
        if st.button("🎫 Submit", key="et_submit"):
            if not title:
                st.error("Title required.")
            else:
                try:
                    tid = execute_query("""INSERT INTO trouble_ticket
                        (ticket_category, date_logged, title, description, status, created_by_employee)
                        VALUES (%s,%s,%s,%s,'new',%s)""",
                        (cat, date.today(), title, desc or None, eid), fetch=False, commit=True)
                    execute_query("""INSERT INTO ticket_status_log
                        (ticket_id, old_status, new_status, changed_by)
                        VALUES (%s, NULL, 'new', %s)""",
                        (tid, eid), fetch=False, commit=True)
                    st.success(f"Ticket #{tid} created!")
                    st.rerun()
                except Exception as e:
                    st.error(f"Error: {e}")


# ─── CUSTOMER SUPPORT TICKETS ────────────────────────────
def show_cs_tickets():
    st.markdown("## 🎫 All Tickets (Customer Support)")
    eid = st.session_state.user["employee_id"]
    show_raise_ticket(eid)

    tickets = execute_query("""SELECT t.*,
        s.first_name as s_fn, s.last_name as s_ln,
        e.first_name as e_fn, e.last_name as e_ln,
        ae.first_name as a_fn, ae.last_name as a_ln
        FROM trouble_ticket t
        LEFT JOIN student s ON t.created_by_student=s.student_id
        LEFT JOIN employee e ON t.created_by_employee=e.employee_id
        LEFT JOIN employee ae ON t.assigned_admin=ae.employee_id
        ORDER BY t.date_logged DESC""")

    admins = execute_query("SELECT employee_id, first_name, last_name, role FROM employee WHERE role IN ('admin','super_admin')")
    admin_map = {f"{a['first_name']} {a['last_name']} ({a['role']})": a["employee_id"] for a in admins}

    if not tickets:
        st.info("No tickets.")
        return

    for t in tickets:
        creator = f"{t['s_fn']} {t['s_ln']} (Student)" if t["created_by_student"] else \
                  f"{t['e_fn']} {t['e_ln']} (Employee)" if t["created_by_employee"] else "Unknown"
        assigned = f"{t['a_fn']} {t['a_ln']}" if t.get("a_fn") else "Unassigned"

        badge_v = "warn" if t["status"] in ("new", "assigned") else ""
        html = f"""
        <p>👤 <b>Created by:</b> {creator}</p>
        <p>📂 <b>Category:</b> {t['ticket_category']}</p>
        <p>📅 <b>Logged:</b> {t['date_logged']}</p>
        <p>📝 <b>Description:</b> {t.get('description') or 'N/A'}</p>
        <p>👨‍💼 <b>Assigned to:</b> {assigned}</p>
        {render_badge(t['status'].upper(), badge_v)}
        """
        st.markdown(render_card(f"🎫 #{t['ticket_id']}: {t['title']}", html), unsafe_allow_html=True)

        if t["status"] == "new" and not t.get("assigned_admin"):
            with st.expander(f"📌 Assign Ticket #{t['ticket_id']}"):
                sel = st.selectbox("Select Admin", list(admin_map.keys()), key=f"assign_{t['ticket_id']}")
                if st.button("✅ Assign", key=f"do_assign_{t['ticket_id']}"):
                    try:
                        adm_id = admin_map[sel]
                        execute_query("""UPDATE trouble_ticket SET assigned_admin=%s, status='assigned'
                                        WHERE ticket_id=%s""",
                                      (adm_id, t["ticket_id"]), fetch=False, commit=True)
                        execute_query("""INSERT INTO ticket_status_log
                            (ticket_id, old_status, new_status, changed_by)
                            VALUES (%s,'new','assigned',%s)""",
                            (t["ticket_id"], eid), fetch=False, commit=True)
                        st.success("Assigned!")
                        st.rerun()
                    except Exception as e:
                        st.error(f"Error: {e}")

        with st.expander(f"📜 Logs #{t['ticket_id']}"):
            logs = execute_query("SELECT * FROM ticket_status_log WHERE ticket_id=%s ORDER BY changed_at",
                                 (t["ticket_id"],))
            for lg in logs:
                st.write(f"⏱ {lg['changed_at']} | {lg.get('old_status','None')} → {lg['new_status']}")


# ─── ADMIN / SUPER ADMIN TICKETS ────────────────────────
def show_admin_tickets():
    st.markdown("## 🎫 My Assigned Tickets")
    eid = st.session_state.user["employee_id"]
    show_raise_ticket(eid)

    status_filter = st.selectbox("Filter by Status", ["all", "new", "assigned", "in-process", "completed"],
                                  key="at_filter")

    query = """SELECT t.*,
        s.first_name as s_fn, s.last_name as s_ln,
        e.first_name as e_fn, e.last_name as e_ln
        FROM trouble_ticket t
        LEFT JOIN student s ON t.created_by_student=s.student_id
        LEFT JOIN employee e ON t.created_by_employee=e.employee_id
        WHERE 1=1"""
    params = []
    if status_filter != "all":
        query += " AND t.status=%s"
        params.append(status_filter)
    query += " ORDER BY t.date_logged DESC"

    tickets = execute_query(query, params)
    if not tickets:
        st.info("No tickets found.")
        return

    for t in tickets:
        creator = f"{t['s_fn']} {t['s_ln']} (Student)" if t["created_by_student"] else \
                  f"{t['e_fn']} {t['e_ln']} (Employee)" if t["created_by_employee"] else "Unknown"
        badge_v = "warn" if t["status"] in ("new", "assigned") else ""
        html = f"""
        <p>👤 <b>Created by:</b> {creator}</p>
        <p>📂 <b>Category:</b> {t['ticket_category']}</p>
        <p>📅 <b>Logged:</b> {t['date_logged']}</p>
        <p>📝 <b>Description:</b> {t.get('description') or 'N/A'}</p>
        <p>🔧 <b>Solution:</b> {t.get('solution') or 'Pending'}</p>
        {render_badge(t['status'].upper(), badge_v)}
        """
        st.markdown(render_card(f"🎫 #{t['ticket_id']}: {t['title']}", html), unsafe_allow_html=True)

        if t.get("assigned_admin") == eid and t["status"] not in ("completed",):
            with st.expander(f"🔧 Update Ticket #{t['ticket_id']}"):
                new_st = st.selectbox("Status",
                    ["assigned", "in-process", "completed"],
                    index=["assigned", "in-process", "completed"].index(t["status"]) if t["status"] in ["assigned", "in-process", "completed"] else 0,
                    key=f"ust_{t['ticket_id']}")
                solution = st.text_area("Solution", t.get("solution") or "", key=f"sol_{t['ticket_id']}")
                if st.button("💾 Update", key=f"upd_{t['ticket_id']}"):
                    try:
                        old_st = t["status"]
                        comp_date = date.today() if new_st == "completed" else None
                        execute_query("""UPDATE trouble_ticket SET status=%s, solution=%s,
                            completion_date=%s WHERE ticket_id=%s""",
                            (new_st, solution or None, comp_date, t["ticket_id"]),
                            fetch=False, commit=True)
                        execute_query("""INSERT INTO ticket_status_log
                            (ticket_id, old_status, new_status, changed_by)
                            VALUES (%s,%s,%s,%s)""",
                            (t["ticket_id"], old_st, new_st, eid), fetch=False, commit=True)
                        st.success("Updated!")
                        st.rerun()
                    except Exception as e:
                        st.error(f"Error: {e}")

        with st.expander(f"📜 Logs #{t['ticket_id']}"):
            logs = execute_query("SELECT * FROM ticket_status_log WHERE ticket_id=%s ORDER BY changed_at",
                                 (t["ticket_id"],))
            for lg in logs:
                st.write(f"⏱ {lg['changed_at']} | {lg.get('old_status','None')} → {lg['new_status']}")


# ─── BOOKS MANAGEMENT (ADMIN / SUPER ADMIN) ─────────────
def show_books_mgmt():
    st.markdown("## 📚 Book Management")

    tab1, tab2, tab3, tab4, tab5 = st.tabs(["📖 All Books", "➕ Add Book", "🏷️ Keywords", "📂 Categories", "🔗 Link Keywords"])

    with tab1:
        books = execute_query("SELECT b.*, c.name as cat_name FROM book b LEFT JOIN category c ON b.category_id=c.category_id ORDER BY b.title")
        if not books:
            st.info("No books.")
        for bk in books:
            authors = execute_query("""SELECT a.name FROM author a
                                       JOIN book_author ba ON a.author_id=ba.author_id
                                       WHERE ba.book_id=%s""", (bk["book_id"],))
            auth_str = ", ".join(a["name"] for a in authors) if authors else "N/A"
            html = f"""
            <p>✍️ <b>Author:</b> {auth_str} | 📂 <b>Category:</b> {bk.get('cat_name') or 'N/A'}</p>
            <p>📖 Format: {bk['format']} | Type: {bk['book_type']} | Option: {bk['purchase_option']}</p>
            <p>📦 Stock: {bk['quantity'] if bk['quantity'] is not None else '∞'} | ⭐ Rating: {bk.get('rating',0)}</p>
            """
            st.markdown(render_card(f"📕 {bk['title']} (ID:{bk['book_id']})", html), unsafe_allow_html=True)

            with st.expander(f"✏️ Edit Book #{bk['book_id']}"):
                c1, c2 = st.columns(2)
                title = c1.text_input("Title", bk["title"], key=f"eb_t_{bk['book_id']}")
                isbn = c2.text_input("ISBN", bk.get("isbn") or "", key=f"eb_i_{bk['book_id']}")
                pub = c1.text_input("Publisher", bk.get("publisher") or "", key=f"eb_p_{bk['book_id']}")
                lang = c2.text_input("Language", bk.get("language") or "English", key=f"eb_l_{bk['book_id']}")
                ed = c1.number_input("Edition", 1, 50, bk.get("edition") or 1, key=f"eb_e_{bk['book_id']}")
                fmt = c2.selectbox("Format", ["hardcover", "softcover", "electronic"],
                    index=["hardcover", "softcover", "electronic"].index(bk["format"]), key=f"eb_f_{bk['book_id']}")
                btype = c1.selectbox("Book Type", ["new", "used"],
                    index=["new", "used"].index(bk["book_type"]), key=f"eb_bt_{bk['book_id']}")
                po = c2.selectbox("Purchase Option", ["rent", "buy", "both"],
                    index=["rent", "buy", "both"].index(bk["purchase_option"]), key=f"eb_po_{bk['book_id']}")
                qty = st.number_input("Quantity (leave -1 for NULL/unlimited)", -1, 9999,
                    bk["quantity"] if bk["quantity"] is not None else -1, key=f"eb_q_{bk['book_id']}")

                cats = execute_query("SELECT category_id, name FROM category ORDER BY name")
                cat_names = ["None"] + [c["name"] for c in cats]
                cat_id_map = {c["name"]: c["category_id"] for c in cats}
                curr_cat = bk.get("cat_name") or "None"
                cat_s = st.selectbox("Category", cat_names,
                    index=cat_names.index(curr_cat) if curr_cat in cat_names else 0, key=f"eb_c_{bk['book_id']}")

                # prices
                st.markdown("**Prices:**")
                prices = execute_query("SELECT * FROM book_price WHERE book_id=%s", (bk["book_id"],))
                for pr in prices:
                    new_price = st.number_input(f"{pr['purchase_option']} price", 0.0, 99999.0,
                        float(pr["price"]), key=f"pr_{bk['book_id']}_{pr['price_id']}")
                    if st.button(f"Update {pr['purchase_option']} price", key=f"upr_{pr['price_id']}"):
                        try:
                            execute_query("UPDATE book_price SET price=%s WHERE price_id=%s",
                                (new_price, pr["price_id"]), fetch=False, commit=True)
                            st.success("Price updated!")
                            st.rerun()
                        except Exception as e:
                            st.error(f"Error: {e}")

                # add price
                st.markdown("**Add Price:**")
                np_opt = st.selectbox("Option", ["buy", "rent"], key=f"np_o_{bk['book_id']}")
                np_val = st.number_input("Price ₹", 0.0, 99999.0, 0.0, key=f"np_v_{bk['book_id']}")
                if st.button("Add Price", key=f"np_add_{bk['book_id']}"):
                    try:
                        execute_query("INSERT INTO book_price (book_id, purchase_option, price) VALUES (%s,%s,%s)",
                            (bk["book_id"], np_opt, np_val), fetch=False, commit=True)
                        st.success("Price added!")
                        st.rerun()
                    except Exception as e:
                        st.error(f"Error: {e}")

                cc1, cc2 = st.columns(2)
                if cc1.button("💾 Save Book", key=f"eb_save_{bk['book_id']}"):
                    q_val = None if qty == -1 else qty
                    c_id = cat_id_map.get(cat_s) if cat_s != "None" else None
                    try:
                        execute_query("""UPDATE book SET title=%s, isbn=%s, publisher=%s, language=%s,
                            edition=%s, format=%s, book_type=%s, purchase_option=%s, quantity=%s,
                            category_id=%s WHERE book_id=%s""",
                            (title, isbn or None, pub or None, lang, ed, fmt, btype, po, q_val, c_id,
                             bk["book_id"]), fetch=False, commit=True)
                        st.success("Book updated!")
                        st.rerun()
                    except Exception as e:
                        st.error(f"Error: {e}")
                if cc2.button("🗑️ Delete Book", key=f"eb_del_{bk['book_id']}"):
                    try:
                        execute_query("DELETE FROM book_price WHERE book_id=%s", (bk["book_id"],), fetch=False, commit=True)
                        execute_query("DELETE FROM book_author WHERE book_id=%s", (bk["book_id"],), fetch=False, commit=True)
                        execute_query("DELETE FROM book_keyword WHERE book_id=%s", (bk["book_id"],), fetch=False, commit=True)
                        execute_query("DELETE FROM course_book WHERE book_id=%s", (bk["book_id"],), fetch=False, commit=True)
                        execute_query("DELETE FROM book WHERE book_id=%s", (bk["book_id"],), fetch=False, commit=True)
                        st.success("Book deleted!")
                        st.rerun()
                    except Exception as e:
                        st.error(f"Error: {e}")

    with tab2:
        st.markdown("### ➕ Add New Book")
        c1, c2 = st.columns(2)
        n_title = c1.text_input("Title", key="nb_title")
        n_isbn = c2.text_input("ISBN", key="nb_isbn")
        n_pub = c1.text_input("Publisher", key="nb_pub")
        n_lang = c2.text_input("Language", value="English", key="nb_lang")
        n_ed = c1.number_input("Edition", 1, 50, 1, key="nb_ed")
        n_fmt = c2.selectbox("Format", ["hardcover", "softcover", "electronic"], key="nb_fmt")
        n_btype = c1.selectbox("Book Type", ["new", "used"], key="nb_btype")
        n_po = c2.selectbox("Purchase Option", ["rent", "buy", "both"], key="nb_po")
        n_qty = st.number_input("Quantity (-1 for NULL/unlimited)", -1, 9999, 10, key="nb_qty")
        n_pubdate = st.date_input("Pub Date", key="nb_pdate")

        cats = execute_query("SELECT category_id, name FROM category ORDER BY name")
        cat_names_new = ["None"] + [c["name"] for c in cats]
        cat_id_map_new = {c["name"]: c["category_id"] for c in cats}
        n_cat = st.selectbox("Category", cat_names_new, key="nb_cat")

        # author
        st.markdown("**Authors** (comma separated names, new ones will be created)")
        n_authors = st.text_input("Author names", key="nb_auth")

        # prices
        n_buy_pr = st.number_input("Buy Price ₹ (0 to skip)", 0.0, 99999.0, 0.0, key="nb_bpr")
        n_rent_pr = st.number_input("Rent Price ₹ (0 to skip)", 0.0, 99999.0, 0.0, key="nb_rpr")

        if st.button("📚 Add Book", key="nb_add"):
            if not n_title:
                st.error("Title required.")
            else:
                try:
                    conn = get_conn()
                    cursor = conn.cursor(dictionary=True)
                    try:
                        cursor.execute("START TRANSACTION")
                        q_val = None if n_qty == -1 else n_qty
                        c_id = cat_id_map_new.get(n_cat) if n_cat != "None" else None
                        cursor.execute("""INSERT INTO book (title, isbn, publisher, pub_date, edition,
                            language, format, book_type, purchase_option, quantity, category_id)
                            VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)""",
                            (n_title, n_isbn or None, n_pub or None, n_pubdate, n_ed,
                             n_lang, n_fmt, n_btype, n_po, q_val, c_id))
                        bid = cursor.lastrowid

                        if n_authors:
                            for aname in [a.strip() for a in n_authors.split(",") if a.strip()]:
                                cursor.execute("SELECT author_id FROM author WHERE name=%s", (aname,))
                                row = cursor.fetchone()
                                if row:
                                    aid = row["author_id"]
                                else:
                                    cursor.execute("INSERT INTO author (name) VALUES (%s)", (aname,))
                                    aid = cursor.lastrowid
                                cursor.execute("INSERT INTO book_author (book_id, author_id) VALUES (%s,%s)", (bid, aid))

                        if n_buy_pr > 0:
                            cursor.execute("INSERT INTO book_price (book_id, purchase_option, price) VALUES (%s,'buy',%s)", (bid, n_buy_pr))
                        if n_rent_pr > 0:
                            cursor.execute("INSERT INTO book_price (book_id, purchase_option, price) VALUES (%s,'rent',%s)", (bid, n_rent_pr))

                        conn.commit()
                        st.success(f"Book #{bid} added!")
                        st.rerun()
                    except Exception as e:
                        conn.rollback()
                        st.error(f"Error: {e}")
                    finally:
                        cursor.close()
                        conn.close()
                except Exception as e:
                    st.error(f"Connection error: {e}")

    with tab3:
        st.markdown("### 🏷️ Keywords")
        kws = execute_query("SELECT * FROM keyword ORDER BY word")
        for kw in kws:
            st.write(f"🏷️ {kw['word']} (ID: {kw['keyword_id']})")
        nk = st.text_input("New Keyword", key="nk_word")
        if st.button("Add Keyword", key="nk_add"):
            if nk:
                try:
                    execute_query("INSERT INTO keyword (word) VALUES (%s)", (nk,), fetch=False, commit=True)
                    st.success("Keyword added!")
                    st.rerun()
                except Exception as e:
                    st.error(f"Error: {e}")

    with tab4:
        st.markdown("### 📂 Categories")
        cats_all = execute_query("""SELECT c.*, pc.name as parent_name FROM category c
                                    LEFT JOIN category pc ON c.parent_category_id=pc.category_id
                                    ORDER BY c.name""")
        for ct in cats_all:
            st.write(f"📂 {ct['name']} (Parent: {ct.get('parent_name') or 'None'}) — ID: {ct['category_id']}")

        nc_name = st.text_input("Category Name", key="nc_name")
        parent_opts = ["None"] + [c["name"] for c in cats_all]
        parent_id_map = {c["name"]: c["category_id"] for c in cats_all}
        nc_parent = st.selectbox("Parent Category", parent_opts, key="nc_parent")
        if st.button("Add Category", key="nc_add"):
            if nc_name:
                try:
                    pid = parent_id_map.get(nc_parent) if nc_parent != "None" else None
                    execute_query("INSERT INTO category (name, parent_category_id) VALUES (%s,%s)",
                        (nc_name, pid), fetch=False, commit=True)
                    st.success("Category added!")
                    st.rerun()
                except Exception as e:
                    st.error(f"Error: {e}")

    with tab5:
        st.markdown("### 🔗 Link Keywords to Books")
        books_all = execute_query("SELECT book_id, title FROM book ORDER BY title")
        kws_all = execute_query("SELECT keyword_id, word FROM keyword ORDER BY word")
        if books_all and kws_all:
            bk_sel = st.selectbox("Book", [f"{b['title']} (ID:{b['book_id']})" for b in books_all], key="lk_bk")
            kw_sel = st.selectbox("Keyword", [f"{k['word']} (ID:{k['keyword_id']})" for k in kws_all], key="lk_kw")
            bid = books_all[[f"{b['title']} (ID:{b['book_id']})" for b in books_all].index(bk_sel)]["book_id"]
            kid = kws_all[[f"{k['word']} (ID:{k['keyword_id']})" for k in kws_all].index(kw_sel)]["keyword_id"]

            existing_kws = execute_query("""SELECT k.word FROM keyword k
                JOIN book_keyword bk ON k.keyword_id=bk.keyword_id
                WHERE bk.book_id=%s""", (bid,))
            if existing_kws:
                st.write("Current keywords: " + ", ".join(k["word"] for k in existing_kws))

            c1, c2 = st.columns(2)
            if c1.button("🔗 Link", key="lk_link"):
                try:
                    execute_query("INSERT INTO book_keyword (book_id, keyword_id) VALUES (%s,%s)",
                        (bid, kid), fetch=False, commit=True)
                    st.success("Linked!")
                    st.rerun()
                except Exception as e:
                    st.error(f"Error (may already be linked): {e}")
            if c2.button("🔓 Unlink", key="lk_unlink"):
                try:
                    execute_query("DELETE FROM book_keyword WHERE book_id=%s AND keyword_id=%s",
                        (bid, kid), fetch=False, commit=True)
                    st.success("Unlinked!")
                    st.rerun()
                except Exception as e:
                    st.error(f"Error: {e}")


# ─── COURSE MANAGEMENT (ADMIN / SUPER ADMIN) ─────────────
def show_courses_mgmt():
    st.markdown("## 🎓 Course Management")

    courses = execute_query("""SELECT c.*, u.name as uni_name FROM course c
                               JOIN university u ON c.university_id=u.university_id
                               ORDER BY c.course_name""")
    if not courses:
        st.info("No courses.")
        return

    for cr in courses:
        html = f"""
        <p>🏫 {cr['uni_name']} | 📅 Year: {cr.get('year','N/A')} | Sem: {cr.get('semester','N/A')}</p>
        """
        st.markdown(render_card(f"📘 {cr['course_name']}", html), unsafe_allow_html=True)

        with st.expander(f"📚 Manage Books for {cr['course_name']}"):
            cbooks = execute_query("""SELECT b.title, b.book_id, cb.association_type FROM book b
                                      JOIN course_book cb ON b.book_id=cb.book_id
                                      WHERE cb.course_id=%s""", (cr["course_id"],))
            for cb in cbooks:
                c1, c2 = st.columns([3, 1])
                c1.write(f"📖 {cb['title']} — {render_badge(cb['association_type'].upper(), 'warn' if cb['association_type']=='recommended' else '')}")
                c1.markdown(render_badge(cb['association_type'].upper(), 'warn' if cb['association_type']=='recommended' else ''), unsafe_allow_html=True)
                if c2.button("🗑️ Remove", key=f"rmcb_{cr['course_id']}_{cb['book_id']}"):
                    try:
                        execute_query("DELETE FROM course_book WHERE course_id=%s AND book_id=%s",
                            (cr["course_id"], cb["book_id"]), fetch=False, commit=True)
                        st.success("Removed!")
                        st.rerun()
                    except Exception as e:
                        st.error(f"Error: {e}")

            st.markdown("**Add Book to Course:**")
            all_books = execute_query("SELECT book_id, title FROM book ORDER BY title")
            if all_books:
                bk_s = st.selectbox("Book", [f"{b['title']} (ID:{b['book_id']})" for b in all_books],
                                     key=f"acb_b_{cr['course_id']}")
                assoc = st.selectbox("Type", ["required", "recommended"], key=f"acb_t_{cr['course_id']}")
                if st.button("➕ Add", key=f"acb_add_{cr['course_id']}"):
                    bid = all_books[[f"{b['title']} (ID:{b['book_id']})" for b in all_books].index(bk_s)]["book_id"]
                    try:
                        execute_query("""INSERT INTO course_book (course_id, book_id, association_type)
                            VALUES (%s,%s,%s)""",
                            (cr["course_id"], bid, assoc), fetch=False, commit=True)
                        st.success("Added!")
                        st.rerun()
                    except Exception as e:
                        st.error(f"Error: {e}")


# ─── EMPLOYEE MANAGEMENT (SUPER ADMIN ONLY) ──────────────
def show_employee_mgmt():
    st.markdown("## 👥 Employee Management")

    emps = execute_query("SELECT * FROM employee ORDER BY first_name")
    for emp in emps:
        html = f"""
        <p>📛 <b>{emp['first_name']} {emp['last_name']}</b></p>
        <p>📧 {emp['email']} | 📞 {emp.get('phone') or 'N/A'}</p>
        <p>🔑 Role: {render_badge(emp['role'].upper(), 'warn' if emp['role']=='super_admin' else '')}</p>
        <p>⚧ Gender: {emp.get('gender') or 'N/A'} | 💰 Salary: ₹{emp.get('salary') or 'N/A'}</p>
        <p>🆔 Aadhaar: {emp.get('aadhaar') or 'N/A'}</p>
        """
        st.markdown(render_card(f"Employee #{emp['employee_id']}", html), unsafe_allow_html=True)

    st.divider()
    st.markdown("### ➕ Add New Employee")
    c1, c2 = st.columns(2)
    fn = c1.text_input("First Name", key="ne_fn")
    ln = c2.text_input("Last Name", key="ne_ln")
    email = st.text_input("Email", key="ne_email")
    temp_pw = st.text_input("Temporary Password", type="password", key="ne_pw")
    gender = st.selectbox("Gender", ["male", "female", "non_binary"], key="ne_gen")
    salary = st.number_input("Salary ₹", 0.0, 9999999.0, 0.0, key="ne_sal")
    aadhaar = st.text_input("Aadhaar (12 digits)", key="ne_aad")
    addr = st.text_area("Address", key="ne_addr")
    phone = st.text_input("Phone", key="ne_ph")
    role = st.selectbox("Role", ["customer_support", "admin", "super_admin"], key="ne_role")

    if st.button("👤 Create Employee", key="ne_create"):
        if not fn or not ln or not email or not temp_pw:
            st.error("Fill required fields (name, email, password).")
        else:
            try:
                hashed = hash_password(temp_pw)
                execute_query("""INSERT INTO employee (first_name, last_name, gender, salary, aadhaar,
                    email, hash, address, phone, role)
                    VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)""",
                    (fn, ln, gender, salary if salary > 0 else None,
                     aadhaar if len(aadhaar) == 12 else None,
                     email, hashed, addr or None, phone or None, role),
                    fetch=False, commit=True)
                st.success("Employee created!")
                st.rerun()
            except Exception as e:
                st.error(f"Error: {e}")