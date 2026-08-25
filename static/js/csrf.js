// CSRF helper: read cookie and set X-CSRFToken on fetch/axios/jQuery
function getCookie(name) {
  let cookieValue = null;
  if (document.cookie && document.cookie !== '') {
    const cookies = document.cookie.split(';');
    for (let i = 0; i < cookies.length; i++) {
      const cookie = cookies[i].trim();
      if (cookie.substring(0, name.length + 1) === (name + '=')) {
        cookieValue = decodeURIComponent(cookie.substring(name.length + 1));
        break;
      }
    }
  }
  return cookieValue;
}

const csrftoken = getCookie('csrftoken');

// For fetch: wrapper that adds header automatically
function csrfFetch(url, options={}) {
  options.headers = options.headers || {};
  if (!('X-CSRFToken' in options.headers) && !('x-csrftoken' in options.headers)) {
    options.headers['X-CSRFToken'] = csrftoken;
  }
  return fetch(url, options);
}

// If axios exists, set default header
if (typeof axios !== 'undefined') {
  axios.defaults.headers.common['X-CSRFToken'] = csrftoken;
}

// If jQuery is present, set beforeSend for AJAX
if (typeof jQuery !== 'undefined') {
  jQuery.ajaxSetup({
    beforeSend: function(xhr, settings) {
      if (!(/^GET|HEAD|OPTIONS|TRACE$/.test(settings.type))) {
        xhr.setRequestHeader('X-CSRFToken', csrftoken);
      }
    }
  });
}

// Expose helper
window.csrfFetch = csrfFetch;
