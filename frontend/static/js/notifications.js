// Notification system shared across all pages
async function fetchUnreadCount() {
    const token = localStorage.getItem('access_token');
    if (!token) return;
    try {
        const res = await fetch('/api/v1/notifications/unread-count', {
            headers: { 'Authorization': `Bearer ${token}` }
        });
        if (!res.ok) return;
        const data = await res.json();
        const badge = document.getElementById('notif-count');
        if (badge) {
            if (data.unread_count > 0) {
                badge.style.display = 'flex';
                badge.textContent = data.unread_count;
            } else {
                badge.style.display = 'none';
            }
        }
    } catch(e) { console.error(e); }
}

async function loadNotifications() {
    const token = localStorage.getItem('access_token');
    const notifList = document.getElementById('notif-list');
    if (!notifList) return;
    try {
        const res = await fetch('/api/v1/notifications/?limit=5', {
            headers: { 'Authorization': `Bearer ${token}` }
        });
        if (!res.ok) throw new Error('Failed');
        const notifications = await res.json();
        if (notifications.length === 0) {
            notifList.innerHTML = '<div class="notif-empty">No notifications</div>';
        } else {
            notifList.innerHTML = notifications.map(n => `
                <div class="notif-item ${n.is_read ? 'read' : ''}" data-id="${n.id}">
                    <i class="fas ${n.type === 'expiry' ? 'fa-clock' : 'fa-info-circle'}" style="color: var(--gold);"></i>
                    <span class="notif-message">${n.message}</span>
                    <span class="notif-time">${new Date(n.created_at).toLocaleTimeString('en-US', {hour:'2-digit', minute:'2-digit'})}</span>
                </div>
            `).join('');
            // Attach click event to mark as read
            notifList.querySelectorAll('.notif-item').forEach(item => {
                item.addEventListener('click', async (e) => {
                    const id = item.dataset.id;
                    try {
                        const token = localStorage.getItem('access_token');
                        await fetch(`/api/v1/notifications/${id}/mark-read`, {
                            method: 'POST',
                            headers: { 'Authorization': `Bearer ${token}` }
                        });
                        fetchUnreadCount();
                        loadNotifications();
                    } catch(e) { console.error(e); }
                });
            });
        }
    } catch(e) { notifList.innerHTML = '<div class="notif-empty">Error loading notifications</div>'; }
}

async function markAllRead() {
    const notifList = document.getElementById('notif-list');
    if (!notifList) return;
    const items = notifList.querySelectorAll('.notif-item');
    if (items.length === 0) return;
    const token = localStorage.getItem('access_token');
    let success = 0;
    for (let item of items) {
        const id = item.dataset.id;
        try {
            const res = await fetch(`/api/v1/notifications/${id}/mark-read`, {
                method: 'POST',
                headers: { 'Authorization': `Bearer ${token}` }
            });
            if (res.ok) success++;
        } catch(e) {}
    }
    fetchUnreadCount();
    loadNotifications();
    if (typeof showToast === 'function') {
        showToast(`${success} notification(s) marked as read`, 'success');
    }
}

function initNotificationBell() {
    const bell = document.getElementById('notif-bell');
    const dropdown = document.getElementById('notif-dropdown');
    if (!bell || !dropdown) return;
    bell.addEventListener('click', (e) => {
        e.stopPropagation();
        dropdown.classList.toggle('active');
        if (dropdown.classList.contains('active')) {
            loadNotifications();
        }
    });
    window.addEventListener('click', () => {
        dropdown.classList.remove('active');
    });
    const markAllBtn = document.getElementById('mark-all-read');
    if (markAllBtn) {
        markAllBtn.addEventListener('click', markAllRead);
    }
    fetchUnreadCount();
    setInterval(fetchUnreadCount, 30000);
}