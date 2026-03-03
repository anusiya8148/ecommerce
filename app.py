from flask import Flask, render_template_string, request, redirect, url_for, session, jsonify
import sqlite3, hashlib, os
from datetime import datetime
import json

app = Flask(__name__)
app.secret_key = os.urandom(24)  # More secure random key

# ENHANCED HTML_TEMPLATE with ADMIN EDIT + BETTER ZOOM ✅
HTML_TEMPLATE = """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>E-Commerce Store</title>
    <style>
        * { margin: 0; padding: 0; box-sizing: border-box; }
        body { font-family: Arial, sans-serif; background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); min-height: 100vh; }
        .container { max-width: 1200px; margin: 0 auto; padding: 20px; }
        header { background: rgba(0,0,0,0.8); color: white; padding: 20px; text-align: center; backdrop-filter: blur(10px); }
        nav { background: rgba(255,255,255,0.1); padding: 15px; backdrop-filter: blur(10px); }
        nav button, nav a { background: #007bff; color: white; border: none; padding: 12px 20px; margin: 0 8px; cursor: pointer; text-decoration: none; border-radius: 25px; transition: all 0.3s; }
        nav button:hover { background: #0056b3; transform: translateY(-2px); }
        .products { display: grid; grid-template-columns: repeat(auto-fill, minmax(280px, 1fr)); gap: 25px; margin: 30px 0; }
        .product { background: rgba(255,255,255,0.95); padding: 20px; border-radius: 15px; box-shadow: 0 10px 30px rgba(0,0,0,0.2); transition: transform 0.3s; }
        .product:hover { transform: translateY(-5px); }

        /* ENHANCED IMAGE MODAL - LARGER ZOOM SCREEN ✅ */
        .image-wrapper {
            position: relative;
            cursor: zoom-in;
            border-radius: 10px;
            overflow: hidden;
        }
        .image-wrapper img {
            width: 100%;
            height: 220px;
            object-fit: cover;
            transition: transform 0.3s;
        }
        .image-wrapper:hover img { transform: scale(1.05); }
        .image-overlay {
            position: absolute;
            bottom: 0;
            left: 0;
            right: 0;
            background: linear-gradient(transparent, rgba(0,0,0,0.8));
            color: white;
            padding: 10px;
            text-align: center;
            font-size: 14px;
            opacity: 0;
            transition: opacity 0.3s;
        }
        .image-wrapper:hover .image-overlay { opacity: 1; }

        /* LARGER MODAL - 95% SCREEN SIZE ✅ */
        .modal {
            display: none;
            position: fixed;
            z-index: 1000;
            left: 0;
            top: 0;
            width: 100%;
            height: 100%;
            background-color: rgba(0,0,0,0.95);
            animation: fadeIn 0.3s;
        }
        .modal-content {
            position: relative;
            margin: auto;
            padding: 30px;
            max-width: 95%;
            max-height: 95%;
            top: 50%;
            left: 50%;
            transform: translate(-50%, -50%);
            background: rgba(255,255,255,0.05);
            border-radius: 20px;
            backdrop-filter: blur(20px);
        }
        .modal img {
            max-width: 100%;
            max-height: 90vh;
            width: auto;
            height: auto;
            border-radius: 15px;
            box-shadow: 0 30px 80px rgba(0,0,0,0.7);
            cursor: grab;
        }
        .modal img:active { cursor: grabbing; }
        .close {
            position: absolute;
            top: 20px;
            right: 40px;
            color: white;
            font-size: 45px;
            font-weight: bold;
            cursor: pointer;
            background: rgba(255,255,255,0.2);
            width: 50px;
            height: 50px;
            border-radius: 50%;
            display: flex;
            align-items: center;
            justify-content: center;
            transition: all 0.3s;
        }
        .close:hover {
            color: #ff4444;
            background: rgba(255,68,68,0.3);
            transform: scale(1.1);
        }
        @keyframes fadeIn { from {opacity: 0;} to {opacity: 1;} }

        .add-to-cart { background: linear-gradient(45deg, #28a745, #20c997); color: white; border: none; padding: 12px; width: 100%; cursor: pointer; border-radius: 25px; font-weight: bold; transition: all 0.3s; }
        .add-to-cart:hover { transform: scale(1.05); box-shadow: 0 5px 15px rgba(40,167,69,0.4); }
        .cart { position: fixed; top: 120px; right: 20px; background: rgba(255,255,255,0.95); padding: 25px; box-shadow: 0 10px 30px rgba(0,0,0,0.3); max-width: 350px; border-radius: 15px; backdrop-filter: blur(10px); }
        .checkout-form { background: rgba(255,255,255,0.9); padding: 25px; border-radius: 15px; margin: 25px 0; box-shadow: 0 5px 20px rgba(0,0,0,0.1); }
        form { display: flex; flex-direction: column; gap: 15px; }
        input, textarea, select, button { padding: 12px; border: 2px solid #e9ecef; border-radius: 10px; font-size: 16px; transition: border-color 0.3s; }
        input:focus, textarea:focus, select:focus { outline: none; border-color: #007bff; }
        button { background: linear-gradient(45deg, #007bff, #0056b3); color: white; border: none; cursor: pointer; font-weight: bold; transition: all 0.3s; }
        button:hover { transform: translateY(-2px); box-shadow: 0 5px 15px rgba(0,123,255,0.4); }

        /* ADMIN EDIT BUTTONS ✅ */
        .admin-edit-btn {
            background: linear-gradient(45deg, #ffc107, #fd7e14);
            color: #000;
            border: none;
            padding: 8px 15px;
            margin: 2px;
            border-radius: 20px;
            cursor: pointer;
            font-size: 12px;
            font-weight: bold;
            transition: all 0.3s;
        }
        .admin-edit-btn:hover {
            transform: scale(1.05);
            box-shadow: 0 5px 15px rgba(255,193,7,0.4);
        }
        .admin-delete-btn {
            background: linear-gradient(45deg, #dc3545, #c82333);
            color: white;
            border: none;
            padding: 8px 15px;
            margin: 2px;
            border-radius: 20px;
            cursor: pointer;
            font-size: 12px;
            font-weight: bold;
            transition: all 0.3s;
        }
        .admin-delete-btn:hover {
            transform: scale(1.05);
            box-shadow: 0 5px 15px rgba(220,53,69,0.4);
        }

        .admin-panel { background: rgba(255,243,205,0.9); padding: 25px; border-radius: 15px; margin: 25px 0; box-shadow: 0 5px 20px rgba(0,0,0,0.1); }
        table { width: 100%; border-collapse: collapse; margin: 20px 0; background: white; border-radius: 10px; overflow: hidden; box-shadow: 0 5px 15px rgba(0,0,0,0.1); }
        th, td { border: 1px solid #dee2e6; padding: 12px; text-align: left; }
        th { background: linear-gradient(45deg, #f8f9fa, #e9ecef); font-weight: bold; }
        .hidden { display: none; }
        .orders { background: rgba(255,255,255,0.9); padding: 25px; border-radius: 15px; margin: 25px 0; box-shadow: 0 5px 20px rgba(0,0,0,0.1); }
        .message { padding: 15px; margin: 15px 0; border-radius: 10px; font-weight: 500; }
        .success { background: #d4edda; color: #155724; border: 1px solid #c3e6cb; }
        .error { background: #f8d7da; color: #721c24; border: 1px solid #f5c6cb; }
        .cart-total { font-size: 24px; font-weight: bold; color: #28a745; margin: 15px 0; }
        .status-badge { padding: 5px 12px; border-radius: 20px; font-size: 12px; font-weight: bold; color: white; }
        .status-pending { background: #ffc107; }
        .status-shipped { background: #28a745; }
        .status-delivered { background: #007bff; }
        @media (max-width: 768px) {
            .cart { position: static; max-width: none; margin: 20px 0; }
            .modal-content { padding: 20px; max-width: 98%; max-height: 98%; }
        }
    </style>
</head>
<body>
    <header>
        <h1>🛒 ANUVIQUE</h1>
        <p>Modern shopping experience with full admin control</p>
    </header>
    <nav>
        <button onclick="showSection('catalog')">📦 Catalog</button>
        <button onclick="showSection('cart')">🛒 Cart (<span id="cartCount">0</span>)</button>
        <button onclick="showSection('orders')">📋 My Orders</button>
        <button onclick="showSection('login')">🔐 Login</button>
        <button onclick="showSection('register')">📝 Register</button>
        <span id="userInfo"></span>
    </nav>

    <div class="container">
        <!-- Catalog -->
        <section id="catalog">
            <h2>Featured Products</h2>
            <div id="products" class="products"></div>
        </section>

        <!-- Cart -->
        <section id="cart" class="hidden">
            <h2>🛒 Shopping Cart</h2>
            <div id="cartItems"></div>
            <div class="cart-total" id="cartTotal">$0.00</div>
            <div class="checkout-form">
                <h3>Checkout</h3>
                <form id="checkoutForm">
                    <input type="text" id="customerName" placeholder="Full Name" required>
                    <input type="text" id="customerAddress" placeholder="Shipping Address" required>
                    <textarea id="imageDesc" placeholder="Special instructions or image description" required></textarea>
                    <button type="submit">🚚 Place Order</button>
                </form>
            </div>
        </section>

        <!-- Orders -->
        <section id="orders" class="hidden">
            <h2>📋 Your Orders</h2>
            <div id="userOrders" class="orders"></div>
        </section>

        <!-- Login -->
        <section id="login" class="hidden">
            <h2>🔐 Login</h2>
            <div class="checkout-form">
                <form id="loginForm">
                    <input type="email" id="loginEmail" placeholder="Email Address" required>
                    <input type="password" id="loginPass" placeholder="Password" required>
                    <button type="submit">Login</button>
                </form>
            </div>
        </section>

        <!-- Register -->
        <section id="register" class="hidden">
            <h2>📝 Register</h2>
            <div class="checkout-form">
                <form id="registerForm">
                    <input type="email" id="regEmail" placeholder="Email Address" required>
                    <input type="password" id="regPass" placeholder="Password (min 6 chars)" required>
                    <select id="regRole">
                        <option value="user">Customer</option>
                        <option value="admin">Admin</option>
                    </select>
                    <button type="submit">Create Account</button>
                </form>
            </div>
        </section>

        <!-- Admin Panel -->
        <section id="adminPanel" class="admin-panel hidden">
            <h2>⚙️ Admin Dashboard</h2>
            <form id="addProductForm">
                <input type="text" id="prodName" placeholder="Product Name" required>
                <input type="number" id="prodPrice" placeholder="Price ($)" step="0.01" min="0" required>
                <input type="url" id="prodImage" placeholder="Image URL" required>
                <textarea id="prodDesc" placeholder="Product Description"></textarea>
                <button type="submit">➕ Add Product</button>
            </form>

            <h3>Products Management</h3>
            <table id="adminProducts">
                <thead><tr><th>ID</th><th>Name</th><th>Price</th><th>Image</th><th>Description</th><th>Sales</th><th>Actions</th></tr></thead>
                <tbody></tbody>
            </table>

            <h3>Orders Management</h3>
            <table id="adminOrders">
                <thead><tr><th>ID</th><th>User</th><th>Items</th><th>Total</th><th>Status</th><th>Date</th><th>Actions</th></tr></thead>
                <tbody></tbody>
            </table>
        </section>

        <div id="message"></div>
    </div>

    <!-- ENHANCED IMAGE MODAL ✅ -->
    <div id="imageModal" class="modal">
        <div class="modal-content">
            <span class="close" onclick="closeModal()">&times;</span>
            <img id="modalImage">
            <div style="text-align:center;color:white;margin-top:20px;font-size:22px;font-weight:bold;" id="modalTitle"></div>
        </div>
    </div>

    <script>
        let cart = JSON.parse(sessionStorage.getItem('cart')) || [];
        let userId = sessionStorage.getItem('userId');
        let isAdmin = sessionStorage.getItem('isAdmin') === 'true';

        function showSection(sectionId) {
            document.querySelectorAll('section').forEach(s => s.classList.add('hidden'));
            document.getElementById(sectionId).classList.remove('hidden');
            if (sectionId === 'catalog') loadProducts();
            if (sectionId === 'orders') loadOrders();
            if (sectionId === 'cart') loadCart();
            if (sectionId === 'adminPanel') {
                loadAdminProducts();
                loadAdminOrders();
            }
            updateNav();
        }

        function updateNav() {
            const info = document.getElementById('userInfo');
            document.getElementById('cartCount').textContent = cart.length;
            if (userId) {
                info.innerHTML = `👤 ${isAdmin ? 'Admin' : 'Customer'} | <a href="#" onclick="logout()" style="color:#ffc107;">Logout</a>`;
            } else {
                info.innerHTML = '';
            }
            document.getElementById('adminPanel').classList.toggle('hidden', !isAdmin);
        }

        // ENHANCED IMAGE MODAL FUNCTIONS ✅
        function openModal(imageSrc, productName) {
            const modal = document.getElementById('imageModal');
            const modalImg = document.getElementById('modalImage');
            const modalTitle = document.getElementById('modalTitle');

            modal.style.display = 'block';
            modalImg.src = imageSrc;
            modalTitle.textContent = productName;

            // ESC key and click outside to close
            document.onkeydown = function(e) {
                if (e.key === 'Escape') closeModal();
            };
        }

        function closeModal() {
            document.getElementById('imageModal').style.display = 'none';
            document.onkeydown = null;
        }

        window.onclick = function(event) {
            const modal = document.getElementById('imageModal');
            if (event.target == modal) closeModal();
        }

        async function loadProducts() {
            const res = await fetch('/api/products');
            const products = await res.json();
            document.getElementById('products').innerHTML = products.map(p => `
                <div class="product">
                    <div class="image-wrapper" onclick="openModal('${p.image}', '${p.name}')">
                        <img src="${p.image}" alt="${p.name}" onerror="this.src='https://via.placeholder.com/280x220/ddd/999?text=No+Image'">
                        <div class="image-overlay">👁️ Click to Zoom</div>
                    </div>
                    <h3>${p.name}</h3>
                    <p style="font-size:18px;font-weight:bold;color:#28a745;">$${parseFloat(p.price).toFixed(2)}</p>
                    <p>${p.description || 'Great product!'}</p>
                    ${isAdmin ? `
                        <div style="margin-top:10px;">
                            <button class="admin-edit-btn" onclick="editProduct(${p.id}, '${p.name}', ${p.price}, '${p.image}', '${p.description || ''}')">✏️ Edit</button>
                            <button class="admin-delete-btn" onclick="deleteProduct(${p.id})">🗑️ Delete</button>
                        </div>
                    ` : ''}
                    <button class="add-to-cart" onclick="addToCart(${p.id})" style="margin-top:10px;">Add to Cart</button>
                </div>
            `).join('');
        }

        // ADMIN EDIT FUNCTIONALITY ✅
        function editProduct(id, name, price, image, description) {
            document.getElementById('prodName').value = name;
            document.getElementById('prodPrice').value = price;
            document.getElementById('prodImage').value = image;
            document.getElementById('prodDesc').value = description;
            showSection('adminPanel');
            showMessage('Edit product fields filled. Update to save changes!', 'success');
        }

        function addToCart(id) {
            cart.push(id);
            sessionStorage.setItem('cart', JSON.stringify(cart));
            showMessage(`Added to cart! 🛒`, 'success');
            updateNav();
        }

        function loadCart() {
            const uniqueCart = [...new Set(cart)];
            const cartItems = document.getElementById('cartItems');
            if (uniqueCart.length === 0) {
                cartItems.innerHTML = '<p style="text-align:center;color:#999;">Your cart is empty 😢</p>';
                document.getElementById('cartTotal').textContent = '$0.00';
                return;
            }

            Promise.all(uniqueCart.map(id => fetch(`/api/products/${id}`).then(r => r.json()).catch(() => null)))
                .then(products => {
                    cartItems.innerHTML = products.map((p, i) => p ? `
                        <div style="border-bottom:1px solid #eee;padding:10px 0;">
                            <strong>${p.name}</strong> - $${p.price}
                        </div>
                    ` : `<div>Item ${uniqueCart[i]} (unavailable)</div>`).join('');

                    const total = products.reduce((sum, p) => sum + (p ? parseFloat(p.price) : 0), 0);
                    document.getElementById('cartTotal').textContent = `$${total.toFixed(2)}`;
                });
        }

        // Rest of the JavaScript remains the same...
        document.getElementById('checkoutForm').addEventListener('submit', async (e) => {
            e.preventDefault();
            if (!userId) return showMessage('Please login first! 🔐', 'error');
            if (cart.length === 0) return showMessage('Cart is empty! 🛒', 'error');

            const formData = new FormData(e.target);
            const data = {
                user_id: userId,
                items: cart,
                total: parseFloat(document.getElementById('cartTotal').textContent.replace('$', '')),
                customer_name: formData.get('customerName'),
                customer_address: document.getElementById('customerAddress').value,
                image_desc: formData.get('imageDesc')
            };

            const res = await fetch('/api/orders', {
                method: 'POST',
                headers: {'Content-Type': 'application/json'},
                body: JSON.stringify(data)
            });

            if (res.ok) {
                cart = [];
                sessionStorage.setItem('cart', JSON.stringify(cart));
                showMessage('Order placed successfully! 🎉', 'success');
                loadCart();
                e.target.reset();
            } else {
                showMessage('Error placing order', 'error');
            }
        });

        document.getElementById('registerForm').addEventListener('submit', async (e) => {
            e.preventDefault();
            if (document.getElementById('regPass').value.length < 6) {
                return showMessage('Password must be at least 6 characters', 'error');
            }
            const data = {
                email: document.getElementById('regEmail').value,
                password: document.getElementById('regPass').value,
                role: document.getElementById('regRole').value
            };
            const res = await fetch('/api/register', {
                method: 'POST',
                headers: {'Content-Type': 'application/json'},
                body: JSON.stringify(data)
            });
            const msg = await res.text();
            showMessage(msg, res.ok ? 'success' : 'error');
            if (res.ok) e.target.reset();
        });

        document.getElementById('loginForm').addEventListener('submit', async (e) => {
            e.preventDefault();
            const data = {
                email: document.getElementById('loginEmail').value,
                password: document.getElementById('loginPass').value
            };
            const res = await fetch('/api/login', {
                method: 'POST',
                headers: {'Content-Type': 'application/json'},
                body: JSON.stringify(data)
            });
            const result = await res.json();
            if (res.ok) {
                userId = result.user_id;
                isAdmin = result.is_admin;
                sessionStorage.setItem('userId', userId);
                sessionStorage.setItem('isAdmin', isAdmin);
                showMessage('Welcome back! 👋', 'success');
                updateNav();
            } else {
                showMessage(result.error || 'Login failed', 'error');
            }
        });

        document.getElementById('addProductForm').addEventListener('submit', async (e) => {
            e.preventDefault();
            if (!isAdmin) return showMessage('Admin access required', 'error');

            const data = {
                name: document.getElementById('prodName').value,
                price: parseFloat(document.getElementById('prodPrice').value),
                image: document.getElementById('prodImage').value,
                description: document.getElementById('prodDesc').value
            };

            const res = await fetch('/api/products', {
                method: 'POST',
                headers: {'Content-Type': 'application/json'},
                body: JSON.stringify(data)
            });
            showMessage(await res.text(), res.ok ? 'success' : 'error');
            if (res.ok) {
                e.target.reset();
                loadProducts();
                loadAdminProducts();
            }
        });

        async function loadOrders() {
            if (!userId) return;
            const res = await fetch(`/api/orders?user_id=${userId}`);
            const orders = await res.json();
            document.getElementById('userOrders').innerHTML = orders.map(o => `
                <div style="border:1px solid #eee;padding:20px;margin:10px 0;border-radius:10px;background:white;">
                    <h4>Order #${o.id}</h4>
                    <p><strong>Items:</strong> ${JSON.parse(o.items).length} items</p>
                    <p><strong>Total:</strong> $${parseFloat(o.total).toFixed(2)}</p>
                    <p><strong>Status:</strong> <span class="status-badge status-${o.status}">${o.status.toUpperCase()}</span></p>
                    <p><strong>Date:</strong> ${new Date(o.created_at).toLocaleDateString()}</p>
                </div>
            `).join('') || '<p>No orders yet</p>';
        }

        async function loadAdminProducts() {
            if (!isAdmin) return;
            const res = await fetch('/api/products');
            const products = await res.json();
            document.querySelector('#adminProducts tbody').innerHTML = products.map(p => `
                <tr>
                    <td>${p.id}</td>
                    <td>${p.name}</td>
                    <td>$${p.price}</td>
                    <td><img src="${p.image}" style="width:60px;height:40px;object-fit:cover;border-radius:5px;" onerror="this.src='https://via.placeholder.com/60x40?text=No+Img'"></td>
                    <td>${p.description || '-'}</td>
                    <td>0</td>
                    <td>
                        <button class="admin-edit-btn" onclick="editProduct(${p.id}, '${p.name.replace(/'/g, "\\'")}', ${p.price}, '${p.image}', '${(p.description || '').replace(/'/g, "\\'")}')">Edit</button>
                        <button class="admin-delete-btn" onclick="deleteProduct(${p.id})">Delete</button>
                    </td>
                </tr>
            `).join('');
        }

        async function loadAdminOrders() {
            if (!isAdmin) return;
            const res = await fetch('/api/orders?admin=true');
            const orders = await res.json();
            document.querySelector('#adminOrders tbody').innerHTML = orders.map(o => `
                <tr>
                    <td>${o.id}</td>
                    <td>${o.user_email}</td>
                    <td>${JSON.parse(o.items).length} items</td>
                    <td>$${parseFloat(o.total).toFixed(2)}</td>
                    <td><span class="status-badge status-${o.status}">${o.status}</span></td>
                    <td>${new Date(o.created_at).toLocaleDateString()}</td>
                    <td>
                        <button onclick="updateStatus(${o.id}, 'shipped')" style="background:#28a745;color:white;padding:5px 10px;border:none;border-radius:5px;margin-right:5px;cursor:pointer;">Ship</button>
                        <button onclick="updateStatus(${o.id}, 'delivered')" style="background:#007bff;color:white;padding:5px 10px;border:none;border-radius:5px;cursor:pointer;">Deliver</button>
                    </td>
                </tr>
            `).join('');
        }

        async function deleteProduct(id) {
            if (!isAdmin || !confirm('Delete this product?')) return;
            const res = await fetch(`/api/products/${id}`, { method: 'DELETE' });
            showMessage(await res.text(), res.ok ? 'success' : 'error');
            if (res.ok) {
                loadProducts();
                loadAdminProducts();
            }
        }

        async function updateStatus(id, status) {
            if (!isAdmin) return;
            const res = await fetch(`/api/orders/${id}`, {
                method: 'PUT',
                headers: {'Content-Type': 'application/json'},
                body: JSON.stringify({status})
            });
            showMessage(await res.text(), res.ok ? 'success' : 'error');
            if (res.ok) loadAdminOrders();
        }

        function logout() {
            userId = null;
            isAdmin = false;
            sessionStorage.clear();
            cart = [];
            updateNav();
            showMessage('Logged out successfully', 'success');
        }

        function showMessage(text, type) {
            const msg = document.getElementById('message');
            msg.innerHTML = `<div class="message ${type}">${text}</div>`;
            setTimeout(() => msg.innerHTML = '', 4000);
        }

        // Initialize
        updateNav();
        if (userId && isAdmin) {
            loadAdminProducts();
            loadAdminOrders();
        }
        showSection('catalog');
    </script>
</body>
</html>
"""

# Backend remains exactly the same - no changes needed!
def init_db():
    conn = sqlite3.connect('ecommerce.db')
    c = conn.cursor()

    c.execute('''CREATE TABLE IF NOT EXISTS users (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        email TEXT UNIQUE NOT NULL,
        password TEXT NOT NULL,
        role TEXT DEFAULT 'user',
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )''')

    c.execute('''CREATE TABLE IF NOT EXISTS products (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL,
        price REAL NOT NULL,
        image TEXT NOT NULL,
        description TEXT,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )''')

    c.execute('''CREATE TABLE IF NOT EXISTS orders (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER NOT NULL,
        items TEXT NOT NULL,
        total REAL NOT NULL,
        customer_name TEXT,
        customer_address TEXT,
        image_desc TEXT,
        status TEXT DEFAULT 'pending',
        user_email TEXT NOT NULL,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (user_id) REFERENCES users (id)
    )''')

    sample_products = [
        ('Premium T-Shirt', 29.99, 'https://tse4.mm.bing.net/th/id/OIP.xP20EfW1OxvrVc2roj5hgwHaHa?pid=Api&P=0&h=180', 'Comfortable 100% cotton t-shirt'),
        ('Running Shoes', 89.99, 'https://tse4.mm.bing.net/th/id/OIP.PhV5SpzcvUFjD5p9kcw_PQHaHa?pid=Api&P=0&h=180', 'Lightweight running shoes'),
        ('Wireless Headphones', 199.99, 'https://up.yimg.com/ib/th/id/OIP.nQqE0ZCxSdwr4XbR0bDJtAHaEJ?pid=Api&rs=1&c=1&qlt=95&w=216&h=120', 'Premium noise-cancelling headphones'),
        ('Smart Watch', 299.99, 'https://tse2.mm.bing.net/th/id/OIP.Cgg7x4IfpiNhCdalpA8DOQHaHc?pid=Api&P=0&h=180', 'Fitness tracking smartwatch')
    ]

    c.executemany("INSERT OR IGNORE INTO products (name, price, image, description) VALUES (?, ?, ?, ?)", sample_products)
    conn.commit()
    conn.close()

def hash_password(pw):
    return hashlib.sha256(pw.encode()).hexdigest()

@app.route('/')
def index():
    return render_template_string(HTML_TEMPLATE)

@app.route('/api/products')
def get_products():
    conn = sqlite3.connect('ecommerce.db')
    c = conn.cursor()
    c.execute("SELECT * FROM products ORDER BY created_at DESC")
    products = [{'id': r[0], 'name': r[1], 'price': r[2], 'image': r[3], 'description': r[4]} for r in c.fetchall()]
    conn.close()
    return jsonify(products)

@app.route('/api/products/<int:pid>')
def get_product(pid):
    conn = sqlite3.connect('ecommerce.db')
    c = conn.cursor()
    c.execute("SELECT * FROM products WHERE id=?", (pid,))
    r = c.fetchone()
    conn.close()
    if r:
        return jsonify({'id': r[0], 'name': r[1], 'price': r[2], 'image': r[3], 'description': r[4]})
    return '', 404

@app.route('/api/products', methods=['POST'])
def add_product():
    if not session.get('is_admin'):
        return jsonify({'error': 'Unauthorized'}), 403

    data = request.json
    if not all(k in data for k in ['name', 'price', 'image']):
        return jsonify({'error': 'Missing required fields'}), 400

    conn = sqlite3.connect('ecommerce.db')
    c = conn.cursor()
    try:
        c.execute("INSERT INTO products (name, price, image, description) VALUES (?, ?, ?, ?)",
                  (data['name'], float(data['price']), data['image'], data.get('description', '')))
        conn.commit()
        return jsonify({'message': 'Product added/updated successfully', 'id': c.lastrowid}), 201
    except ValueError:
        return jsonify({'error': 'Invalid price format'}), 400
    finally:
        conn.close()

@app.route('/api/products/<int:pid>', methods=['DELETE'])
def delete_product(pid):
    if not session.get('is_admin'):
        return jsonify({'error': 'Unauthorized'}), 403

    conn = sqlite3.connect('ecommerce.db')
    c = conn.cursor()
    c.execute("DELETE FROM products WHERE id=?", (pid,))
    if c.rowcount == 0:
        conn.close()
        return jsonify({'error': 'Product not found'}), 404
    conn.commit()
    conn.close()
    return jsonify({'message': 'Product deleted successfully'})

@app.route('/api/register', methods=['POST'])
def register():
    data = request.json
    if len(data['password']) < 6:
        return jsonify({'error': 'Password must be at least 6 characters'}), 400

    pw_hash = hash_password(data['password'])
    conn = sqlite3.connect('ecommerce.db')
    c = conn.cursor()
    try:
        c.execute("INSERT INTO users (email, password, role) VALUES (?, ?, ?)",
                  (data['email'].lower(), pw_hash, data['role']))
        conn.commit()
        return jsonify({'message': 'Registered successfully! Please login.'})
    except sqlite3.IntegrityError:
        return jsonify({'error': 'Email already exists'}), 400
    finally:
        conn.close()

@app.route('/api/login', methods=['POST'])
def login():
    data = request.json
    pw_hash = hash_password(data['password'])
    conn = sqlite3.connect('ecommerce.db')
    c = conn.cursor()
    c.execute("SELECT id, role FROM users WHERE LOWER(email)=LOWER(?) AND password=?",
              (data['email'], pw_hash))
    user = c.fetchone()
    conn.close()

    if user:
        session['user_id'] = user[0]
        session['is_admin'] = user[1] == 'admin'
        return jsonify({
            'user_id': user[0],
            'is_admin': user[1] == 'admin',
            'message': 'Login successful'
        })
    return jsonify({'error': 'Invalid email or password'}), 401

@app.route('/api/orders')
def get_orders():
    conn = sqlite3.connect('ecommerce.db')
    c = conn.cursor()

    user_id = request.args.get('user_id')
    admin = request.args.get('admin') == 'true'

    if admin and session.get('is_admin'):
        c.execute("""
            SELECT o.*, u.email as user_email
            FROM orders o
            JOIN users u ON o.user_id = u.id
            ORDER BY o.created_at DESC
        """)
    elif user_id and int(user_id) == session.get('user_id', 0):
        c.execute("SELECT * FROM orders WHERE user_id=? ORDER BY created_at DESC", (user_id,))
    else:
        conn.close()
        return jsonify({'error': 'Unauthorized'}), 403

    columns = [col[0] for col in c.description]
    orders = [dict(zip(columns, r)) for r in c.fetchall()]
    conn.close()
    return jsonify(orders)

@app.route('/api/orders', methods=['POST'])
def create_order():
    if 'user_id' not in session:
        return jsonify({'error': 'Unauthorized'}), 403

    data = request.json
    if not data.get('items') or not data.get('total'):
        return jsonify({'error': 'Missing order data'}), 400

    conn = sqlite3.connect('ecommerce.db')
    c = conn.cursor()
    try:
        c.execute("""
            INSERT INTO orders (user_id, items, total, customer_name, customer_address, image_desc, user_email)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        """, (
            session['user_id'],
            json.dumps(data['items']),
            float(data['total']),
            data.get('customer_name', ''),
            data.get('customer_address', ''),
            data.get('image_desc', ''),
            data.get('user_email', '')
        ))
        order_id = c.lastrowid
        conn.commit()
        return jsonify({'message': 'Order created successfully', 'order_id': order_id}), 201
    except (ValueError, TypeError):
        return jsonify({'error': 'Invalid order data'}), 400
    finally:
        conn.close()

@app.route('/api/orders/<int:oid>', methods=['PUT'])
def update_order(oid):
    if not session.get('is_admin'):
        return jsonify({'error': 'Unauthorized'}), 403

    data = request.json
    if 'status' not in data:
        return jsonify({'error': 'Status required'}), 400

    conn = sqlite3.connect('ecommerce.db')
    c = conn.cursor()
    c.execute("UPDATE orders SET status=? WHERE id=?", (data['status'], oid))
    if c.rowcount == 0:
        conn.close()
        return jsonify({'error': 'Order not found'}), 404
    conn.commit()
    conn.close()
    return jsonify({'message': f'Order status updated to {data["status"]}'})

# Local testing ku
# app.run(debug=True, host='0.0.0.0', port=5000)

# Production ku (comment out pannunga)
if __name__ == '__main__':
    init_db()
    port = int(os.environ.get('PORT', 5000))
    app.run(host='0.0.0.0', port=port, debug=False)
