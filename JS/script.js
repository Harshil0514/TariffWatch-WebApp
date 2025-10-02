document.addEventListener('DOMContentLoaded', () => {
    
    // --- THIS FUNCTION IS UPDATED ---
    async function updateLoginStatus() {
        const userAccessLi = document.getElementById('user-access-li');
        const welcomeContainer = document.getElementById('welcome-message-container');
        const heroButton = document.getElementById('hero-explore-btn');

        if (!userAccessLi || !welcomeContainer || !heroButton) return;

        try {
            const response = await fetch('/api/status');
            const data = await response.json();

            if (data.logged_in) {
                // User is logged in
                userAccessLi.innerHTML = `<a href="/logout" class="btn btn-secondary"><i class="fas fa-sign-out-alt"></i> Logout</a>`;
                
                // Add the welcome message to its own container
                welcomeContainer.innerHTML = `<h2>Welcome, <span class="highlight">${data.user_name}</span></h2>`;
                
                // Hide the original "Explore" button
                heroButton.style.display = 'none';
            } 
        } catch (error) {
            console.log("Not logged in. Page will show default content.");
        }
    }

    // --- Smooth Scrolling for Navigation Links ---
    const navLinks = document.querySelectorAll('.navbar nav ul li a');
    navLinks.forEach(link => {
        link.addEventListener('click', (e) => {
            const href = e.currentTarget.getAttribute('href');
            if (href && href.startsWith("#")) {
                e.preventDefault();
                const targetSection = document.querySelector(href);
                if (targetSection) {
                    window.scrollTo({
                        top: targetSection.offsetTop - 80,
                        behavior: 'smooth'
                    });
                }
            }
        });
    });

    // --- Tab Buttons for Gainers & Losers Section ---
    const tabButtons = document.querySelectorAll('.tab-buttons .btn');
    const gainersLosersGrid = document.querySelector('.gainers-losers-grid');

    async function loadGainersLosers(country) {
        if (!gainersLosersGrid) return;
        gainersLosersGrid.innerHTML = `<div class="card" style="grid-column: 1 / -1; text-align: center; padding: 50px;"><h3>Loading data for ${country}...</h3></div>`;
        try {
            const response = await fetch(`/api/gainers-losers/${country.toLowerCase()}`);
            if (!response.ok) throw new Error(`HTTP error! status: ${response.status}`);
            const data = await response.json(); 
            let gainersHtml = `<div class="card"><h3>Top 5 Gainers (${data.country})</h3><ul>`;
            data.gainers.forEach(item => { gainersHtml += `<li>${item.sector} <span class="change-positive">${item.change}</span></li>`; });
            gainersHtml += `</ul></div>`;
            let losersHtml = `<div class="card"><h3>Top 5 Losers (${data.country})</h3><ul>`;
            data.losers.forEach(item => { losersHtml += `<li>${item.sector} <span class="change-negative">${item.change}</span></li>`; });
            losersHtml += `</ul></div>`;
            gainersLosersGrid.innerHTML = gainersHtml + losersHtml;
        } catch (error) {
            console.error("Failed to load gainers/losers data:", error);
        }
    }

    if (tabButtons.length > 0) {
        tabButtons.forEach(button => {
            button.addEventListener('click', () => {
                tabButtons.forEach(btn => btn.classList.remove('active'));
                button.classList.add('active');
                const country = button.textContent;
                loadGainersLosers(country);
            });
        });
        tabButtons[0].click();
    }

    // --- Render Charts & Map ---
    function renderDashboardVisuals() {
        // Bar Chart
        const usaIndiaCtx = document.getElementById('usaIndiaTariffChart')?.getContext('2d');
        if (usaIndiaCtx) {
            fetch('/api/chart/usa-india').then(res => res.json()).then(data => {
                new Chart(usaIndiaCtx, { type: 'bar', data: { labels: data.labels, datasets: [{ label: 'Tariff Rate (%)', data: data.values, backgroundColor: 'rgba(74, 144, 226, 0.6)', borderColor: 'rgba(74, 144, 226, 1)', borderWidth: 1 }] }, options: { scales: { y: { beginAtZero: true, ticks: { color: '#E0E0E0' } }, x: { ticks: { color: '#E0E0E0' } } }, plugins: { legend: { display: false } } } });
            }).catch(error => console.error("Failed to render USA-India chart:", error));
        }

        // Line Chart
        const globalTrendsCtx = document.getElementById('globalTrendsChart')?.getContext('2d');
        if (globalTrendsCtx) {
            fetch('/api/chart/global-trends').then(res => res.json()).then(data => {
                new Chart(globalTrendsCtx, { type: 'line', data: { labels: data.labels, datasets: [{ label: 'Average Tariff Rate (%)', data: data.values, backgroundColor: 'rgba(255, 215, 0, 0.2)', borderColor: 'rgba(255, 215, 0, 1)', borderWidth: 2, tension: 0.4, fill: true }] }, options: { scales: { y: { beginAtZero: false, ticks: { color: '#E0E0E0' } }, x: { ticks: { color: '#E0E0E0' } } }, plugins: { legend: { display: false } } } });
            }).catch(error => console.error("Failed to render Global Trends chart:", error));
        }

        // Global Map
        const mapContainer = document.getElementById('map-container');
        if (mapContainer) {
            Promise.all([ fetch('/api/map/tariff-rates'), fetch('/data/countries.geojson') ]).then(([tariffRes, geojsonRes]) => Promise.all([tariffRes.json(), geojsonRes.json()])).then(([tariffRates, geojsonData]) => {
                const map = L.map('map-container', { center: [20, 0], zoom: 2, scrollWheelZoom: false });
                L.tileLayer('https://{s}.basemaps.cartocdn.com/dark_all/{z}/{x}/{y}{r}.png', { attribution: '&copy; OpenStreetMap &copy; CARTO', subdomains: 'abcd', maxZoom: 19 }).addTo(map);
                function getColor(rate) { if (rate === undefined) return '#555'; return rate > 20 ? '#d73027' : rate > 15 ? '#f46d43' : rate > 10 ? '#fdae61' : rate > 5  ? '#fee090' : '#abd9e9'; }
                let geojsonLayer = L.geoJson(geojsonData, { 
                    style: (feature) => ({ fillColor: getColor(tariffRates[feature.id]), weight: 0.5, opacity: 1, color: '#333', fillOpacity: 0.7 }),
                    onEachFeature: (feature, layer) => {
                        layer.on({
                            mouseover: (e) => {
                                e.target.setStyle({ weight: 3, color: '#FFD700', fillOpacity: 0.9 });
                                e.target.bringToFront();
                            },
                            mouseout: (e) => { geojsonLayer.resetStyle(e.target); }
                        });
                        const rate = tariffRates[feature.id];
                        const content = rate !== undefined ? `<b>${feature.properties.name}</b><br/>Tariff Rate: ${rate}%` : `<b>${feature.properties.name}</b><br/>No data`;
                        layer.bindTooltip(content, { className: 'map-tooltip', sticky: true });
                    }
                }).addTo(map);
                const legend = L.control({ position: 'bottomright' });
                legend.onAdd = function () {
                    const div = L.DomUtil.create('div', 'info legend');
                    div.innerHTML += '<h4>Tariff Rate</h4>';
                    [0, 5, 10, 15, 20].forEach((from, i, arr) => {
                        const to = arr[i + 1];
                        div.innerHTML += `<i style="background:${getColor(from + 1)}"></i> ${from}${to ? '&ndash;' + to + '%' : '+%'}<br>`;
                    });
                    div.innerHTML += '<i style="background:#555"></i> No Data';
                    return div;
                };
                legend.addTo(map);
                setTimeout(() => map.invalidateSize(), 100);
            }).catch(error => console.error("Failed to render global map:", error));
        }
    }
    
    // Call all functions on page load
    updateLoginStatus();
    renderDashboardVisuals();
});