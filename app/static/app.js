const state = {
  token: localStorage.getItem("shopcart_token") || null,
  user: JSON.parse(localStorage.getItem("shopcart_user") || "null"),
};

const els = {
  userGreeting: document.getElementById("userGreeting"),
  authOpenBtn: document.getElementById("authOpenBtn"),
  logoutBtn: document.getElementById("logoutBtn"),
  authPanel: document.getElementById("authPanel"),
  loginTab: document.getElementById("loginTab"),
  registerTab: document.getElementById("registerTab"),
  loginForm: document.getElementById("loginForm"),
  registerForm: document.getElementById("registerForm"),
  toast: document.getElementById("toast"),
  productGrid: document.getElementById("productGrid"),
  searchInput: document.getElementById("searchInput"),
  categorySelect: document.getElementById("categorySelect"),
  maxPriceInput: document.getElementById("maxPriceInput"),
  applyFilterBtn: document.getElementById("applyFilterBtn"),
  cartCount: document.getElementById("cartCount"),
  cartItems: document.getElementById("cartItems"),
  cartSubtotal: document.getElementById("cartSubtotal"),
  promoInput: document.getElementById("promoInput"),
  regionSelect: document.getElementById("regionSelect"),
  checkoutBtn: document.getElementById("checkoutBtn"),
  ordersList: document.getElementById("ordersList"),
};

function showToast(msg, isError = false) {
  els.toast.textContent = msg;
  els.toast.className = `toast ${isError ? "err" : "ok"}`;
}

async function api(path, options = {}) {
  const headers = { "Content-Type": "application/json", ...(options.headers || {}) };
  if (state.token) {
    headers["Authorization"] = `Bearer ${state.token}`;
  }
  const res = await fetch(path, { ...options, headers });
  const data = await res.json().catch(() => ({}));
  if (!res.ok) {
    throw new Error(data.detail || `Request failed (${res.status})`);
  }
  return data;
}

function updateAuthUI() {
  if (state.user) {
    els.userGreeting.textContent = `Hi, ${state.user.full_name}`;
    els.authOpenBtn.classList.add("hidden");
    els.logoutBtn.classList.remove("hidden");
    els.authPanel.classList.add("hidden");
  } else {
    els.userGreeting.textContent = "Guest";
    els.authOpenBtn.classList.remove("hidden");
    els.logoutBtn.classList.add("hidden");
  }
}

async function loadProducts() {
  const params = new URLSearchParams();
  if (els.searchInput.value.trim()) params.set("q", els.searchInput.value.trim());
  if (els.categorySelect.value) params.set("category", els.categorySelect.value);
  if (els.maxPriceInput.value) params.set("max_price", els.maxPriceInput.value);
  const query = params.toString() ? `?${params.toString()}` : "";
  const products = await api(`/api/products${query}`);

  if (products.length === 0) {
    els.productGrid.innerHTML = `<p class="muted">No matching products found.</p>`;
    return;
  }

  els.productGrid.innerHTML = products
    .map((p) => {
      const stockBadge =
        p.stock === 0
          ? `<span class="badge badge-out">Out of Stock</span>`
          : p.low_stock
          ? `<span class="badge badge-low">Low Stock (${p.stock} left)</span>`
          : `<span class="muted">In stock: ${p.stock}</span>`;
      return `
      <article class="product-card" data-testid="product-card-${p.id}">
        <div>
          <span class="badge">${p.category}</span>
          <h3>${p.name}</h3>
          <p class="muted">${p.description}</p>
        </div>
        <div>
          <div class="price">€${p.price.toFixed(2)}</div>
          <div>${stockBadge}</div>
          <button
            class="btn btn-primary full-width"
            data-testid="add-to-cart-${p.id}"
            onclick="addToCart(${p.id})"
            ${p.stock === 0 ? "disabled" : ""}
          >Add to Cart</button>
        </div>
      </article>`;
    })
    .join("");
}

async function loadCart() {
  if (!state.token) {
    els.cartCount.textContent = "0";
    els.cartSubtotal.textContent = "€0.00";
    els.cartItems.innerHTML = `<p class="muted">Sign in to view your cart.</p>`;
    return;
  }
  const cart = await api("/api/cart");
  els.cartCount.textContent = String(cart.item_count);
  els.cartSubtotal.textContent = `€${cart.subtotal.toFixed(2)}`;
  if (cart.items.length === 0) {
    els.cartItems.innerHTML = `<p class="muted">Your cart is empty.</p>`;
    return;
  }
  els.cartItems.innerHTML = cart.items
    .map(
      (item) => `
      <div class="cart-item" data-testid="cart-item-${item.product_id}">
        <div>
          <strong>${item.name}</strong>
          <div class="muted">€${item.unit_price.toFixed(2)} × ${item.quantity} = €${item.line_total.toFixed(2)}</div>
        </div>
        <div class="qty-controls">
          <button class="btn btn-secondary" data-testid="dec-qty-${item.product_id}" onclick="updateQty(${item.product_id}, ${item.quantity - 1})">-</button>
          <span>${item.quantity}</span>
          <button class="btn btn-secondary" data-testid="inc-qty-${item.product_id}" onclick="updateQty(${item.product_id}, ${item.quantity + 1})">+</button>
          <button class="btn btn-danger" data-testid="remove-item-${item.product_id}" onclick="removeItem(${item.product_id})">×</button>
        </div>
      </div>`
    )
    .join("");
}

async function loadOrders() {
  if (!state.token) {
    els.ordersList.innerHTML = `<p class="muted">Sign in to view order history.</p>`;
    return;
  }
  const orders = await api("/api/orders");
  if (orders.length === 0) {
    els.ordersList.innerHTML = `<p class="muted">No orders yet.</p>`;
    return;
  }
  els.ordersList.innerHTML = orders
    .map(
      (o) => `
      <div class="order-card" data-testid="order-card-${o.id}">
        <div><strong>Order #${o.id}</strong> — ${o.status.toUpperCase()}</div>
        <div>Subtotal: €${o.subtotal.toFixed(2)} | Discount: -€${o.discount.toFixed(2)}</div>
        <div>Shipping: €${o.shipping.toFixed(2)} | Tax: €${o.tax.toFixed(2)}</div>
        <div><strong>Total: €${o.total.toFixed(2)}</strong></div>
      </div>`
    )
    .join("");
}

window.addToCart = async (productId) => {
  if (!state.token) {
    els.authPanel.classList.remove("hidden");
    showToast("Please sign in first to add items to your cart.", true);
    return;
  }
  try {
    await api("/api/cart/items", {
      method: "POST",
      body: JSON.stringify({ product_id: productId, quantity: 1 }),
    });
    showToast("Added item to cart.");
    await loadCart();
  } catch (err) {
    showToast(err.message, true);
  }
};

window.updateQty = async (productId, quantity) => {
  try {
    await api(`/api/cart/items/${productId}`, {
      method: "PUT",
      body: JSON.stringify({ quantity }),
    });
    await loadCart();
  } catch (err) {
    showToast(err.message, true);
  }
};

window.removeItem = async (productId) => {
  try {
    await api(`/api/cart/items/${productId}`, { method: "DELETE" });
    await loadCart();
  } catch (err) {
    showToast(err.message, true);
  }
};

els.authOpenBtn.addEventListener("click", () => els.authPanel.classList.toggle("hidden"));
els.loginTab.addEventListener("click", () => {
  els.loginTab.classList.add("active");
  els.registerTab.classList.remove("active");
  els.loginForm.classList.remove("hidden");
  els.registerForm.classList.add("hidden");
});
els.registerTab.addEventListener("click", () => {
  els.registerTab.classList.add("active");
  els.loginTab.classList.remove("active");
  els.registerForm.classList.remove("hidden");
  els.loginForm.classList.add("hidden");
});

els.loginForm.addEventListener("submit", async (e) => {
  e.preventDefault();
  try {
    const res = await api("/api/auth/login", {
      method: "POST",
      body: JSON.stringify({
        email: document.getElementById("loginEmail").value,
        password: document.getElementById("loginPassword").value,
      }),
    });
    state.token = res.access_token;
    state.user = res.user;
    localStorage.setItem("shopcart_token", state.token);
    localStorage.setItem("shopcart_user", JSON.stringify(state.user));
    updateAuthUI();
    showToast(`Welcome back, ${state.user.full_name}!`);
    await Promise.all([loadCart(), loadOrders()]);
  } catch (err) {
    showToast(err.message, true);
  }
});

els.registerForm.addEventListener("submit", async (e) => {
  e.preventDefault();
  try {
    const res = await api("/api/auth/register", {
      method: "POST",
      body: JSON.stringify({
        full_name: document.getElementById("regName").value,
        email: document.getElementById("regEmail").value,
        password: document.getElementById("regPassword").value,
      }),
    });
    state.token = res.access_token;
    state.user = res.user;
    localStorage.setItem("shopcart_token", state.token);
    localStorage.setItem("shopcart_user", JSON.stringify(state.user));
    updateAuthUI();
    showToast(`Account created for ${state.user.full_name}!`);
    await Promise.all([loadCart(), loadOrders()]);
  } catch (err) {
    showToast(err.message, true);
  }
});

els.logoutBtn.addEventListener("click", async () => {
  state.token = null;
  state.user = null;
  localStorage.removeItem("shopcart_token");
  localStorage.removeItem("shopcart_user");
  updateAuthUI();
  await Promise.all([loadCart(), loadOrders()]);
  showToast("Signed out.");
});

els.applyFilterBtn.addEventListener("click", () => loadProducts());

els.checkoutBtn.addEventListener("click", async () => {
  if (!state.token) {
    els.authPanel.classList.remove("hidden");
    showToast("Please sign in to checkout.", true);
    return;
  }
  try {
    const promo = els.promoInput.value.trim() || null;
    const region = els.regionSelect.value;
    const order = await api("/api/orders/checkout", {
      method: "POST",
      body: JSON.stringify({ promo_code: promo, region }),
    });
    showToast(`Order #${order.id} confirmed! Total: €${order.total.toFixed(2)}`);
    els.promoInput.value = "";
    await Promise.all([loadProducts(), loadCart(), loadOrders()]);
  } catch (err) {
    showToast(err.message, true);
  }
});

updateAuthUI();
loadProducts();
loadCart();
loadOrders();
