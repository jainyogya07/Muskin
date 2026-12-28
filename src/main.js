import './style.css';
import { boot } from './core/app.js';
const bar = document.getElementById('bar'), wait = document.getElementById('wait');
boot({ mount: document.getElementById('game'), bar: (k, text) => { if (k != null) bar.style.transform = `scaleX(${k})`; wait.hidden = k >= 1; } }).catch((e) => { console.error(e); document.getElementById('msg').textContent = 'Game shuru nahi ho paya: ' + e.message; });
