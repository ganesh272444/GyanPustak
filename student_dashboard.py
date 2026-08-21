import streamlit as st
from db import execute_query, execute_transaction, get_conn
from styles import render_card, render_badge
from datetime import date


# ─── PROFILE ─────────────────────────────────────────────
def show_profile():
    st.markdown("## 📝 My Profile")
    s = st.session_state.user
    sid = s["student_id"]
    rows = execute_query("""SELECT s.*, u.name as uni_name FROM student s
                            LEFT JOIN university u ON s.university_id=u.university_id
                            WHERE s.student_id=%s""", (sid,))
    if not rows:
        st.error("Profile not found.")
        return
    p = rows[0]
    html = f"""
    <p>📛 <b>Name:</b> {p['first_name']} {p['last_name']}</p>
    <p>📧 <b>Email:</b> {p['email']}</p>
    <p>📞 <b>Phone:</b> {p.get('phone') or 'N/A'}</p>
    <p>🏠 <b>Address:</b> {p.get('address') or 'N/A'}</p>
    <p>🎂 <b>DOB:</b> {p.get('dob') or 'N/A'}</p>
    <p>🏫 <b>University:</b> {p.get('uni_name') or 'N/A'}</p>
    <p>📚 <b>Major:</b> {p.get('major') or 'N/A'}</p>
    <p>🎓 <b>Status:</b> {p.get('student_status')}</p>
    <p>📅 <b>Year:</b> {p.get('year_of_study') or 'N/A'}</p>
    """
    st.markdown(render_card("Student Info", html), unsafe_allow_html=True)

    with st.expander("✏️ Update Profile"):
        unis = execute_query("SELECT university_id, name FROM university ORDER BY name")
        uni_map = {u["name"]: u["university_id"] for u in unis}
        uni_names = ["None"] + list(uni_map.keys())
        curr_uni = p.get("uni_name") or "None"
        curr_idx = uni_names.index(curr_uni) if curr_uni in uni_names else 0

        c1, c2 = st.columns(2)
        fn = c1.text_input("First Name", p["first_name"], key="pf_fn")
        ln = c2.text_input("Last Name", p["last_name"], key="pf_ln")
        addr = st.text_area("Address", p.get("address") or "", key="pf_addr")
        phone = st.text_input("Phone", p.get("phone") or "", key="pf_ph")
        dob = st.date_input("DOB", p.get("dob") or date(2000, 1, 1), key="pf_dob")
        uni_sel = st.selectbox("University", uni_names, index=curr_idx, key="pf_uni")
        major = st.text_input("Major", p.get("major") or "", key="pf_maj")
        status = st.selectbox("Status", ["graduate", "undergraduate"],
                              index=0 if p["student_status"] == "graduate" else 1, key="pf_st")
        year = st.number_input("Year of Study", 1, 6, p.get("year_of_study") or 1, key="pf_yr")

        if st.button("💾 Save Changes", key="pf_save"):
            uid = uni_map.get(uni_sel) if uni_sel != "None" else None
            try:
                execute_query("""UPDATE student SET first_name=%s, last_name=%s, address=%s,
                    phone=%s, dob=%s, university_id=%s, major=%s, student_status=%s,
                    year_of_study=%s WHERE student_id=%s""",
                    (fn, ln, addr or None, phone or None, dob, uid, major or None, status, year, sid),
                    fetch=False, commit=True)
                st.success("✅ Profile updated!")
                st.rerun()
            except Exception as e:
                st.error(f"Error: {e}")


# ─── SHOP ────────────────────────────────────────────────
def show_shop():
    st.markdown("## 🛒 Book Shop")
    sid = st.session_state.user["student_id"]

    c1, c2 = st.columns([3, 1])
    search = c1.text_input("🔍 Search by title, author, keyword", key="shop_search")

    cats = execute_query("SELECT category_id, name FROM category ORDER BY name")
    cat_map = {"All": None}
    for c in cats:
        cat_map[c["name"]] = c["category_id"]
    cat_sel = c2.selectbox("📂 Category", list(cat_map.keys()), key="shop_cat")

    query = """SELECT DISTINCT b.* FROM book b
               LEFT JOIN book_author ba ON b.book_id=ba.book_id
               LEFT JOIN author a ON ba.author_id=a.author_id
               LEFT JOIN book_keyword bk ON b.book_id=bk.book_id
               LEFT JOIN keyword k ON bk.keyword_id=k.keyword_id
               WHERE 1=1"""
    params = []
    if search:
        query += " AND (b.title LIKE %s OR a.name LIKE %s OR k.word LIKE %s)"
        params += [f"%{search}%"] * 3
    if cat_map[cat_sel]:
        query += " AND b.category_id=%s"
        params.append(cat_map[cat_sel])
    query += " ORDER BY b.title"

    books = execute_query(query, params)
    if not books:
        st.info("No books found.")
        return

    for bk in books:
        render_book_card(bk, sid, prefix="shop")


def render_book_card(bk, sid, prefix="shop"):
    authors = execute_query("""SELECT a.name FROM author a
                               JOIN book_author ba ON a.author_id=ba.author_id
                               WHERE ba.book_id=%s""", (bk["book_id"],))
    auth_str = ", ".join(a["name"] for a in authors) if authors else "Unknown"
    prices = execute_query("SELECT purchase_option, price FROM book_price WHERE book_id=%s", (bk["book_id"],))
    price_map = {p["purchase_option"]: p["price"] for p in prices}

    stock_text = "∞ (Electronic)" if bk["quantity"] is None else str(bk["quantity"])
    stock_color = "neon-green" if bk["quantity"] is None or (bk["quantity"] and bk["quantity"] > 0) else "danger"

    html = f"""
    <p>✍️ <b>Author:</b> {auth_str}</p>
    <p>📖 <b>Format:</b> {bk['format']} | <b>Type:</b> {bk['book_type']} | <b>Edition:</b> {bk.get('edition',1)}</p>
    <p>🏷️ <b>ISBN:</b> {bk.get('isbn','N/A')} | <b>Language:</b> {bk.get('language','English')}</p>
    <p>⭐ <b>Rating:</b> {bk.get('rating',0)}/5</p>
    <p class="stock-tag">📦 <b>Stock:</b> {stock_text}</p>
    """
    for opt, pr in price_map.items():
        html += f'<p class="price-tag">💰 {opt.upper()}: ₹{pr}</p>'

    st.markdown(render_card(f"📕 {bk['title']}", html), unsafe_allow_html=True)

    key_base = f"{prefix}_{bk['book_id']}"
    max_qty = 99 if bk["quantity"] is None else bk["quantity"]
    if max_qty == 0 and bk["quantity"] is not None:
        st.warning("Out of stock!")
        return

    qty = st.number_input("Qty", 1, max_qty, 1, key=f"{key_base}_qty")

    opts = []
    po = bk["purchase_option"]
    if po in ("buy", "both"):
        opts.append("buy")
    if po in ("rent", "both"):
        opts.append("rent")

    cols = st.columns(len(opts))
    for i, opt in enumerate(opts):
        if cols[i].button(f"{'🛒 Buy' if opt=='buy' else '📦 Rent'}", key=f"{key_base}_{opt}"):
            add_to_cart(sid, bk["book_id"], opt, qty)


def add_to_cart(sid, book_id, purchase_option, qty):
    try:
        cart = execute_query("SELECT cart_id FROM cart WHERE student_id=%s", (sid,))
        if not cart:
            cid = execute_query("INSERT INTO cart (student_id, date_created) VALUES (%s,%s)",
                                (sid, date.today()), fetch=False, commit=True)
        else:
            cid = cart[0]["cart_id"]

        existing = execute_query("SELECT * FROM cart_item WHERE cart_id=%s AND book_id=%s", (cid, book_id))
        if existing:
            execute_query("""UPDATE cart_item SET quantity=%s, purchase_option=%s
                            WHERE cart_id=%s AND book_id=%s""",
                          (qty, purchase_option, cid, book_id), fetch=False, commit=True)
            st.success("✅ Cart updated!")
        else:
            execute_query("""INSERT INTO cart_item (cart_id, book_id, purchase_option, quantity)
                            VALUES (%s,%s,%s,%s)""",
                          (cid, book_id, purchase_option, qty), fetch=False, commit=True)
            st.success("✅ Added to cart!")

        execute_query("UPDATE cart SET date_updated=%s WHERE cart_id=%s",
                      (date.today(), cid), fetch=False, commit=True)
    except Exception as e:
        st.error(f"Error: {e}")


# ─── COURSES ─────────────────────────────────────────────
def show_courses():
    st.markdown("## 🎓 Courses")
    sid = st.session_state.user["student_id"]

    courses = execute_query("""SELECT c.*, u.name as uni_name FROM course c
                               JOIN university u ON c.university_id=u.university_id
                               ORDER BY c.course_name""")
    if not courses:
        st.info("No courses found.")
        return

    for cr in courses:
        insts = execute_query("""SELECT i.first_name, i.last_name FROM instructor i
                                 JOIN course_instructor ci ON i.instructor_id=ci.instructor_id
                                 WHERE ci.course_id=%s""", (cr["course_id"],))
        inst_str = ", ".join(f"{i['first_name']} {i['last_name']}" for i in insts) if insts else "TBD"

        depts = execute_query("""SELECT d.name FROM department d
                                 JOIN course_dept cd ON d.dept_id=cd.dept_id
                                 WHERE cd.course_id=%s""", (cr["course_id"],))
        dept_str = ", ".join(d["name"] for d in depts) if depts else "N/A"

        html = f"""
        <p>🏫 <b>University:</b> {cr['uni_name']}</p>
        <p>🏢 <b>Department:</b> {dept_str}</p>
        <p>👨‍🏫 <b>Instructor:</b> {inst_str}</p>
        <p>📅 <b>Year:</b> {cr.get('year','N/A')} | <b>Semester:</b> {cr.get('semester','N/A')}</p>
        """
        st.markdown(render_card(f"📘 {cr['course_name']}", html), unsafe_allow_html=True)

        with st.expander(f"📚 Books for {cr['course_name']}"):
            cbooks = execute_query("""SELECT b.*, cb.association_type FROM book b
                                      JOIN course_book cb ON b.book_id=cb.book_id
                                      WHERE cb.course_id=%s""", (cr["course_id"],))
            if not cbooks:
                st.info("No books linked.")
            else:
                for cb in cbooks:
                    badge = render_badge(cb["association_type"].upper(),
                                         "warn" if cb["association_type"] == "recommended" else "")
                    st.markdown(badge, unsafe_allow_html=True)
                    render_book_card(cb, sid, prefix=f"crs_{cr['course_id']}")


# ─── CART ─────────────────────────────────────────────────
def show_cart():
    st.markdown("## 🛒 My Cart")
    sid = st.session_state.user["student_id"]

    cart = execute_query("SELECT cart_id FROM cart WHERE student_id=%s", (sid,))
    if not cart:
        st.info("Your cart is empty.")
        return
    cid = cart[0]["cart_id"]

    items = execute_query("""SELECT ci.*, b.title, b.format, b.quantity as stock,
                             bp.price FROM cart_item ci
                             JOIN book b ON ci.book_id=b.book_id
                             LEFT JOIN book_price bp ON b.book_id=bp.book_id
                                AND ci.purchase_option=bp.purchase_option
                             WHERE ci.cart_id=%s""", (cid,))
    if not items:
        st.info("Your cart is empty.")
        return

    total = 0
    for it in items:
        line = float(it["price"] or 0) * it["quantity"]
        total += line
        html = f"""
        <p>📖 <b>{it['title']}</b></p>
        <p>🏷️ {it['purchase_option'].upper()} | Qty: {it['quantity']} | ₹{it['price']} each</p>
        <p class="price-tag">Subtotal: ₹{line:.2f}</p>
        """
        st.markdown(render_card("Cart Item", html), unsafe_allow_html=True)
        if st.button(f"🗑️ Remove", key=f"rm_{it['book_id']}"):
            try:
                execute_query("DELETE FROM cart_item WHERE cart_id=%s AND book_id=%s",
                              (cid, it["book_id"]), fetch=False, commit=True)
                st.success("Removed!")
                st.rerun()
            except Exception as e:
                st.error(f"Error: {e}")

    st.markdown(f"### 💰 Total: ₹{total:.2f}")
    st.divider()

    st.markdown("### 📦 Checkout")
    shipping = st.selectbox("Shipping", ["standard", "2-day", "1-day"], key="co_ship")
    cc_num = st.text_input("Card Number", key="co_ccn")
    cc_exp = st.text_input("Expiry (MM/YYYY)", key="co_exp")
    cc_name = st.text_input("Cardholder Name", key="co_name")
    cc_type = st.text_input("Card Type", key="co_type")

    if st.button("✅ Confirm Order", key="co_confirm"):
        if not cc_num or not cc_exp or not cc_name:
            st.error("Fill all payment details.")
            return
        try:
            conn = get_conn()
            cursor = conn.cursor(dictionary=True)
            try:
                cursor.execute("START TRANSACTION")
                # check stock
                for it in items:
                    if it["stock"] is not None and it["quantity"] > it["stock"]:
                        raise Exception(f"Not enough stock for {it['title']}")

                cursor.execute("""INSERT INTO order_tbl (student_id, cart_id, date_created,
                    shipping_type, cc_number, cc_expiry, cc_holder, cc_type, order_status)
                    VALUES (%s,%s,%s,%s,%s,%s,%s,%s,'new')""",
                    (sid, cid, date.today(), shipping, cc_num, cc_exp, cc_name, cc_type))
                oid = cursor.lastrowid

                for it in items:
                    cursor.execute("""INSERT INTO order_item (order_id, book_id, purchase_option,
                        price_at_purchase, quantity) VALUES (%s,%s,%s,%s,%s)""",
                        (oid, it["book_id"], it["purchase_option"], it["price"], it["quantity"]))
                    if it["stock"] is not None:
                        cursor.execute("UPDATE book SET quantity=quantity-%s WHERE book_id=%s",
                                       (it["quantity"], it["book_id"]))

                cursor.execute("DELETE FROM cart_item WHERE cart_id=%s", (cid,))
                cursor.execute("UPDATE cart SET date_updated=%s WHERE cart_id=%s", (date.today(), cid))
                conn.commit()
                st.success(f"🎉 Order #{oid} placed!")
                st.rerun()
            except Exception as e:
                conn.rollback()
                st.error(f"Error: {e}")
            finally:
                cursor.close()
                conn.close()
        except Exception as e:
            st.error(f"Connection error: {e}")


# ─── ORDERS ──────────────────────────────────────────────
def show_orders():
    st.markdown("## 📋 My Orders")
    sid = st.session_state.user["student_id"]

    orders = execute_query("""SELECT * FROM order_tbl WHERE student_id=%s
                              ORDER BY date_created DESC""", (sid,))
    if not orders:
        st.info("No orders yet.")
        return

    for o in orders:
        badge_v = ""
        if o["order_status"] in ("shipped", "canceled"):
            badge_v = "danger" if o["order_status"] == "canceled" else ""
        elif o["order_status"] == "new":
            badge_v = "warn"

        items = execute_query("""SELECT oi.*, b.title FROM order_item oi
                                 JOIN book b ON oi.book_id=b.book_id
                                 WHERE oi.order_id=%s""", (o["order_id"],))
        item_html = ""
        for it in items:
            item_html += f"<p>📖 {it['title']} x{it['quantity']} ({it['purchase_option']}) — ₹{it['price_at_purchase']}</p>"

        html = f"""
        <p>📅 <b>Date:</b> {o['date_created']} | <b>Shipping:</b> {o['shipping_type']}</p>
        {render_badge(o['order_status'].upper(), badge_v)}
        {item_html}
        """
        st.markdown(render_card(f"Order #{o['order_id']}", html), unsafe_allow_html=True)

        if o["order_status"] not in ("shipped", "canceled"):
            if st.button(f"❌ Cancel Order #{o['order_id']}", key=f"cancel_{o['order_id']}"):
                try:
                    conn = get_conn()
                    cursor = conn.cursor(dictionary=True)
                    try:
                        cursor.execute("START TRANSACTION")
                        cursor.execute("UPDATE order_tbl SET order_status='canceled' WHERE order_id=%s",
                                       (o["order_id"],))
                        for it in items:
                            bk = execute_query("SELECT quantity FROM book WHERE book_id=%s", (it["book_id"],))
                            if bk and bk[0]["quantity"] is not None:
                                cursor.execute("UPDATE book SET quantity=quantity+%s WHERE book_id=%s",
                                               (it["quantity"], it["book_id"]))
                        conn.commit()
                        st.success("Order canceled & stock restored.")
                        st.rerun()
                    except Exception as e:
                        conn.rollback()
                        st.error(f"Error: {e}")
                    finally:
                        cursor.close()
                        conn.close()
                except Exception as e:
                    st.error(f"Connection error: {e}")


# ─── TICKETS ─────────────────────────────────────────────
def show_tickets():
    st.markdown("## 🎫 Trouble Tickets")
    sid = st.session_state.user["student_id"]

    tickets = execute_query("""SELECT * FROM trouble_ticket WHERE created_by_student=%s
                               ORDER BY date_logged DESC""", (sid,))

    with st.expander("➕ Raise New Ticket"):
        cat = st.selectbox("Category", ["user profile", "products", "cart", "orders", "other"], key="tk_cat")
        title = st.text_input("Title", key="tk_title")
        desc = st.text_area("Description", key="tk_desc")
        if st.button("🎫 Submit Ticket", key="tk_submit"):
            if not title:
                st.error("Title required.")
            else:
                try:
                    tid = execute_query("""INSERT INTO trouble_ticket
                        (ticket_category, date_logged, title, description, status, created_by_student)
                        VALUES (%s,%s,%s,%s,'new',%s)""",
                        (cat, date.today(), title, desc or None, sid), fetch=False, commit=True)
                    execute_query("""INSERT INTO ticket_status_log
                        (ticket_id, old_status, new_status, changed_by)
                        VALUES (%s, NULL, 'new', %s)""",
                        (tid, sid), fetch=False, commit=True)
                    st.success(f"Ticket #{tid} created!")
                    st.rerun()
                except Exception as e:
                    st.error(f"Error: {e}")

    if not tickets:
        st.info("No tickets.")
        return

    for t in tickets:
        badge_v = "warn" if t["status"] in ("new", "assigned") else "" if t["status"] == "completed" else "danger"
        html = f"""
        <p>📂 <b>Category:</b> {t['ticket_category']}</p>
        <p>📅 <b>Logged:</b> {t['date_logged']}</p>
        <p>📝 <b>Description:</b> {t.get('description') or 'N/A'}</p>
        <p>🔧 <b>Solution:</b> {t.get('solution') or 'Pending'}</p>
        {render_badge(t['status'].upper(), badge_v)}
        """
        st.markdown(render_card(f"🎫 {t['title']}", html), unsafe_allow_html=True)

        with st.expander(f"📜 Logs for Ticket #{t['ticket_id']}"):
            logs = execute_query("""SELECT * FROM ticket_status_log WHERE ticket_id=%s
                                    ORDER BY changed_at""", (t["ticket_id"],))
            for lg in logs:
                st.write(f"⏱ {lg['changed_at']} | {lg.get('old_status','None')} → {lg['new_status']}")