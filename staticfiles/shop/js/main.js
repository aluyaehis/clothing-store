document.addEventListener('DOMContentLoaded', () => {
  console.log('🧠 JS Loaded!');

  // Add button logic
  document.querySelectorAll('.add-btn').forEach((btn) => {
    btn.addEventListener('click', (e) => {
      e.preventDefault(); // ✅ Prevent page reload
      const id = btn.dataset.id;

      fetch(`/cart/add/${id}/`, {
        // ✅ use 'id' not 'productId'
        method: 'POST',
        headers: {
          'X-CSRFToken': getCookie('csrftoken'),
          Accept: 'application/json',
          'X-Requested-With': 'XMLHttpRequest',
        },
      })
        .then((res) => res.json())
        .then((data) => {
          console.log('✅ Item added:', data);
          window.location.reload(); // ✅ reload to reflect cart
        })
        .catch((err) => console.error('❌ Add failed:', err));
    });
  });

  // Remove button logic
  document.querySelectorAll('.remove-btn').forEach((btn) => {
    btn.addEventListener('click', (e) => {
      e.preventDefault();
      const id = btn.dataset.id;

      fetch(`/cart/remove/${id}/`, {
        method: 'POST',
        headers: {
          'X-CSRFToken': getCookie('csrftoken'),
          Accept: 'application/json',
          'X-Requested-With': 'XMLHttpRequest',
        },
      })
        .then((res) => res.json())
        .then((data) => {
          console.log('❌ Item removed:', data);
          window.location.reload();
        })
        .catch((err) => console.error('❌ Remove failed:', err));
    });
  });

  // Helper function
  function getCookie(name) {
    let cookieValue = null;
    if (document.cookie && document.cookie !== '') {
      const cookies = document.cookie.split(';');
      for (let i = 0; i < cookies.length; i++) {
        const cookie = cookies[i].trim();
        if (cookie.substring(0, name.length + 1) === name + '=') {
          cookieValue = decodeURIComponent(cookie.substring(name.length + 1));
          break;
        }
      }
    }
    return cookieValue;
  }
});
