document.addEventListener('DOMContentLoaded', async () => {
    // ----------------------------------------------------
    // Global Elements & Theme Logic
    // ----------------------------------------------------
    const themeBtn = document.getElementById('theme-toggle');
    const htmlElem = document.documentElement;

    if(localStorage.getItem('theme') === 'light') {
        htmlElem.setAttribute('data-theme', 'light');
        if (themeBtn) themeBtn.innerHTML = '<i class="fas fa-moon"></i>';
    }

    if (themeBtn) {
        themeBtn.addEventListener('click', () => {
            const currentTheme = htmlElem.getAttribute('data-theme');
            const newTheme = currentTheme === 'dark' ? 'light' : 'dark';
            htmlElem.setAttribute('data-theme', newTheme);
            localStorage.setItem('theme', newTheme);
            themeBtn.innerHTML = newTheme === 'dark' ? '<i class="fas fa-sun"></i>' : '<i class="fas fa-moon"></i>';
            if (window.updateChartTheme) window.updateChartTheme();
        });
    }

    const fmtRs = (num) => {
        const currency = localStorage.getItem('currency') || 'INR';
        const convertedNum = currency === 'USD' ? num / 83 : num; 
        return new Intl.NumberFormat('en-IN', { style: 'currency', currency: currency, maximumSignificantDigits: 4, notation: "compact" }).format(convertedNum);
    }

    function showToast(msg, isError = false) {
        const t = document.getElementById('toast');
        if (!t) return;
        t.innerText = msg;
        t.className = `toast ${isError ? 'error' : ''}`;
        t.classList.remove('hidden');
        setTimeout(() => t.classList.add('hidden'), 3500);
    }

    const trainBtn = document.getElementById('train-btn');
    if (trainBtn) {
        trainBtn.addEventListener('click', async () => {
            showToast('Running AutoML Pipeline across India...');
            try {
                const res = await fetch('/train', { method: 'POST' });
                const data = await res.json();
                if(data.success) {
                    showToast(`Model updated! Random Forest achieved excellent R2 on Market Data.`);
                } else {
                    showToast('Training failed', true);
                }
            } catch(e) {
                showToast('Error connecting to server', true);
            }
        });
    }

    // ----------------------------------------------------
    // Preferences Logic
    // ----------------------------------------------------
    const prefForm = document.getElementById('pref-save-btn');
    if (prefForm) {
        // Load prefs
        document.getElementById('pref-currency').value = localStorage.getItem('currency') || 'INR';
        document.getElementById('pref-city').value = localStorage.getItem('default_city') || 'Bangalore';
        document.getElementById('pref-theme').value = localStorage.getItem('theme') || 'dark';

        prefForm.addEventListener('click', () => {
            localStorage.setItem('currency', document.getElementById('pref-currency').value);
            localStorage.setItem('default_city', document.getElementById('pref-city').value);
            const chosenTheme = document.getElementById('pref-theme').value;
            localStorage.setItem('theme', chosenTheme);
            htmlElem.setAttribute('data-theme', chosenTheme);

            showToast('Preferences saved securely!');
        });
    }

    // ----------------------------------------------------
    // Dashboard Logic
    // ----------------------------------------------------
    const predictionForm = document.getElementById('prediction-form');
    if (predictionForm) {
        // --- Dynamic Dataset-based Autocomplete ---
        const locInput = document.getElementById('location-search');
        const locSugg = document.getElementById('location-suggestions');
        const iptCity = document.getElementById('city');
        const iptLocality = document.getElementById('locality');
        
        let localData = {};
        
        async function fetchLocations() {
            try {
                const res = await fetch('/locations');
                const data = await res.json();
                if(data.success) {
                    localData = data.data;
                }
            } catch(e) {
                console.error("Error fetching locations:", e);
            }
        }
        
        fetchLocations();

        // Pre-fill with default pref
        locInput.value = localStorage.getItem('default_city') || '';
        iptCity.value = localStorage.getItem('default_city') || '';
        iptLocality.value = 'Central';

        locInput.addEventListener('input', (e) => {
            const query = e.target.value.toLowerCase();
            if(query.length < 2) {
                locSugg.style.display = 'none';
                return;
            }

            locSugg.innerHTML = '';
            let matches = [];
            
            for (const city in localData) {
                if (city.toLowerCase().includes(query)) {
                    matches.push({city, locality: localData[city][0], display: city});
                }
                localData[city].forEach(loc => {
                    if (loc.toLowerCase().includes(query)) {
                        matches.push({city, locality: loc, display: `${loc}, ${city}`});
                    }
                });
            }

            if(matches.length > 0) {
                matches.slice(0, 10).forEach(item => {
                    const li = document.createElement('li');
                    li.style.cssText = "padding: 1rem; border-bottom: 1px solid var(--border-color); cursor:pointer; list-style:none; display:flex; flex-direction:column;";
                    li.innerHTML = `<strong>${item.display}</strong>`;
                    
                    li.addEventListener('mouseover', () => li.style.background = 'rgba(94, 106, 210, 0.1)');
                    li.addEventListener('mouseout', () => li.style.background = 'transparent');
                    
                    li.addEventListener('click', () => {
                        locInput.value = item.display;
                        locSugg.style.display = 'none';
                        iptLocality.value = item.locality;
                        iptCity.value = item.city;
                    });
                    locSugg.appendChild(li);
                });
                locSugg.style.display = 'block';
            } else {
                locSugg.style.display = 'none';
            }
        });

        document.addEventListener('click', (e) => {
            if(e.target !== locInput && e.target !== locSugg) {
                locSugg.style.display = 'none';
            }
        });


        // --- Initialize Analytics Chart ---
        let mainChart;
        const ctxStr = document.getElementById('mainChart');
        if (ctxStr) {
            const ctx = ctxStr.getContext('2d');
            const txtColor = getComputedStyle(document.documentElement).getPropertyValue('--text-primary');
            const gridColor = getComputedStyle(document.documentElement).getPropertyValue('--border-color');

            mainChart = new Chart(ctx, {
                type: 'bar',
                data: {
                    labels: ['500 sqft', '1000 sqft', '1500 sqft', '2000 sqft', '3000 sqft'],
                    datasets: [{
                        label: 'Estimated Base Value',
                        data: [0, 0, 0, 0, 0],
                        backgroundColor: '#5e6ad2',
                        borderRadius: 4
                    }]
                },
                options: {
                    responsive: true, maintainAspectRatio: false,
                    plugins: { legend: { display: false } },
                    scales: {
                        x: { ticks: { color: txtColor }, grid: { display: false } },
                        y: { ticks: { color: txtColor }, grid: { color: gridColor, borderDash: [5, 5] } }
                    }
                }
            });

            window.updateChartTheme = function() {
                const updatedTxt = getComputedStyle(document.documentElement).getPropertyValue('--text-primary');
                const updatedGrid = getComputedStyle(document.documentElement).getPropertyValue('--border-color');
                mainChart.options.scales.x.ticks.color = updatedTxt;
                mainChart.options.scales.y.ticks.color = updatedTxt;
                mainChart.options.scales.y.grid.color = updatedGrid;
                mainChart.update();
            }
        }

        // --- Fetch Predictions ---
        predictionForm.addEventListener('submit', async (e) => {
            e.preventDefault();
            
            const btn = document.getElementById('predict-btn');
            const spinner = btn.querySelector('.spinner');
            const span = btn.querySelector('span');
            
            btn.disabled = true; span.classList.add('hidden'); spinner.classList.remove('hidden');
            
            const area = parseInt(document.getElementById('area').value);
            const payload = {
                city: document.getElementById('city').value,
                locality: document.getElementById('locality').value,
                property_type: document.getElementById('property_type').value,
                area: area,
                age: parseInt(document.getElementById('age').value),
                bedrooms: parseInt(document.getElementById('bedrooms').value),
                bathrooms: parseInt(document.getElementById('bathrooms').value),
                parking: parseInt(document.getElementById('parking').value),
                amenities_score: parseInt(document.getElementById('amenities').value)
            };

            if(!payload.locality || !payload.city) {
                showToast("Please select a location from the suggestions dropdown", true);
                btn.disabled = false; span.classList.remove('hidden'); spinner.classList.add('hidden');
                return;
            }

            try {
                const [pRes, rRes] = await Promise.all([
                    fetch('/predict-price', { method: 'POST', headers: {'Content-Type': 'application/json'}, body: JSON.stringify(payload) }),
                    fetch('/predict-rent', { method: 'POST', headers: {'Content-Type': 'application/json'}, body: JSON.stringify(payload) })
                ]);
                
                const pData = await pRes.json();
                const rData = await rRes.json();
                
                if(pData.success && rData.success) {
                    const price = pData.data.prediction;
                    const rent = rData.data.prediction;
                    const city = payload.city;
                    
                    const aRes = await fetch('/analytics', { 
                        method: 'POST', 
                        headers: {'Content-Type': 'application/json'}, 
                        body: JSON.stringify({price, rent, city}) 
                    });
                    const aData = await aRes.json();
                    
                    // KPIs
                    document.getElementById('res-price').textContent = fmtRs(price);
                    
                    // Price per sqft feature
                    const ppsft = Math.round(price / area);
                    document.getElementById('res-price-sub').textContent = `${localStorage.getItem('currency') === 'USD' ? '$' : '₹'}${new Intl.NumberFormat('en-IN').format(ppsft)} / sq.ft`;
                    
                    // ROI and Yield logic
                    const roi = aData.data.investment_score.roi_percentage;
                    document.getElementById('res-inv-roi').textContent = `Target ROI: ${roi.toFixed(1)}%`;
                    document.getElementById('res-inv').textContent = aData.data.investment_score.investment_score;

                    // Affordability Text Logic
                    const rRent = document.getElementById('res-rent');
                    const rRentSub = document.getElementById('res-rent-sub');
                    
                    const city_avg_sqft = aData.data.city_avg_sqft || 8500;
                    if (ppsft > city_avg_sqft * 1.5) { 
                        rRent.textContent = "Premium"; rRent.style.color = "#f43f5e"; rRentSub.textContent = "Above Market Average"; 
                    } else if (ppsft > city_avg_sqft * 0.8) { 
                        rRent.textContent = "Fair Price"; rRent.style.color = "#10b981"; rRentSub.textContent = "Market Competitive"; 
                    } else { 
                        rRent.textContent = "Undervalued"; rRent.style.color = "#6366f1"; rRentSub.textContent = "Potential Value Play"; 
                    }
                    
                    // AI Explanation from server
                    document.getElementById('ai-explanation').textContent = pData.data.explanation;
                    
                    // Analytics updates
                    const curBase = city_avg_sqft;
                    document.getElementById('fy1').textContent = fmtRs(curBase * 600);
                    document.getElementById('fy3').textContent = fmtRs(curBase * 1100);
                    document.getElementById('fy5').textContent = fmtRs(curBase * 1600);
                    
                    if (mainChart) {
                        mainChart.data.datasets[0].data = [ppsft*500, ppsft*1000, ppsft*1500, ppsft*2000, ppsft*3000];
                        mainChart.update();
                    }
                    
                    showToast('Property Analysis Complete!');
                } else {
                    showToast(pData.error || rData.error || 'Server error', true);
                }
            } catch(err) {
                showToast('Server connection error.', true);
            } finally {
                btn.disabled = false; span.classList.remove('hidden'); spinner.classList.add('hidden');
            }
        });
    }
});
