/**
 * Terror Attacks Timeline Map - Main Application
 */

// ========================================
// Global State
// ========================================
const state = {
    map: null,
    markers: [],
    markersLayer: null,
    drawnItems: null,
    drawControl: null,
    currentMode: 'single', // 'single', 'range', 'area'
    selectedDate: new Date('1948-05-14'),
    startDate: new Date('1948-05-14'),
    endDate: new Date('2026-12-31'),
    selectedAttacks: [],
    isDrawing: false,
    // Timeline zoom/pan state - discrete levels (0-4)
    zoomLevel: 0,      // Current zoom level (0-4)
    panOffset: 0,      // Pan offset in percentage of total timeline
    minZoom: 0,
    maxZoom: 4
};

// Zoom level definitions: years visible in viewport
const ZOOM_LEVELS = {
    0: { years: 78, label: 'All', showMonths: false },       // All years (1948-2026)
    1: { years: 10, label: '10 Years', showMonths: false },  // 10 years visible
    2: { years: 5, label: '5 Years', showMonths: false },    // 5 years visible
    3: { years: 2, label: '2 Years', showMonths: false },    // 2 years visible
    4: { years: 1, label: '1 Year', showMonths: true }       // 1 year with months
};

const TOTAL_YEARS = 78; // 1948-2026
const START_YEAR = 1948;
const END_YEAR = 2026;

// ========================================
// Constants
// ========================================
const START_DATE = new Date('1948-05-14');
const END_DATE = new Date('2026-12-31');
const TOTAL_DAYS = Math.floor((END_DATE - START_DATE) / (1000 * 60 * 60 * 24));

// ========================================
// Initialization
// ========================================
document.addEventListener('DOMContentLoaded', async () => {
    // Load data from JSON first
    await loadData();

    // Then initialize everything
    initMap();
    initTimeline();
    initTimelineZoom();
    initRangeControls();
    initModeSelector();
    initAreaSelection();
    addAttackMarkers();
    updateStats([]);
});

// ========================================
// Map Initialization
// ========================================
function initMap() {
    // Initialize map centered on Israel
    state.map = L.map('map', {
        center: [31.5, 34.8],
        zoom: 8,
        zoomControl: true,
        attributionControl: true
    });

    // Add lighter dark tile layer (Stadia Alidade Smooth Dark)
    L.tileLayer('https://tiles.stadiamaps.com/tiles/alidade_smooth_dark/{z}/{x}/{y}{r}.png', {
        attribution: '&copy; <a href="https://stadiamaps.com/">Stadia Maps</a> &copy; <a href="https://openmaptiles.org/">OpenMapTiles</a> &copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a>',
        maxZoom: 20
    }).addTo(state.map);

    // Create markers layer
    state.markersLayer = L.layerGroup().addTo(state.map);

    // Initialize draw layer for area selection
    state.drawnItems = new L.FeatureGroup();
    state.map.addLayer(state.drawnItems);
}

// ========================================
// Attack Markers
// ========================================
function addAttackMarkers() {
    terrorAttacks.forEach(attack => {
        const marker = createMarker(attack);
        state.markers.push({ attack, marker });
    });
}

function createMarker(attack) {
    const size = getMarkerSize(attack.killed);

    const marker = L.circleMarker(attack.coordinates, {
        radius: size,
        fillColor: '#e94560',
        color: '#fff',
        weight: 2,
        opacity: 1,
        fillOpacity: 0.8
    });

    marker.bindPopup(createPopupContent(attack), {
        className: 'custom-popup'
    });

    marker.on('click', () => {
        selectAttack(attack);
    });

    return marker;
}

function getMarkerSize(killed) {
    if (killed === 0) return 6;
    if (killed <= 5) return 8;
    if (killed <= 10) return 10;
    if (killed <= 20) return 14;
    if (killed <= 50) return 18;
    return 24;
}

function createPopupContent(attack) {
    return `
        <div class="popup-content">
            <h3>${attack.location}</h3>
            <div class="date">${formatDate(new Date(attack.date))}</div>
            <div class="description">${attack.description}</div>
            <div class="stats">
                <span class="killed"><strong>${attack.killed}</strong> killed</span>
                <span class="wounded"><strong>${attack.wounded}</strong> wounded</span>
            </div>
        </div>
    `;
}

function showMarkers(attacks) {
    state.markersLayer.clearLayers();

    attacks.forEach(attack => {
        const markerData = state.markers.find(m => m.attack.id === attack.id);
        if (markerData) {
            markerData.marker.addTo(state.markersLayer);
        }
    });

    // Fit bounds if there are markers
    if (attacks.length > 0) {
        const coords = attacks.map(a => a.coordinates);
        if (coords.length === 1) {
            state.map.setView(coords[0], 12);
        } else if (coords.length > 1) {
            const bounds = L.latLngBounds(coords);
            state.map.fitBounds(bounds, { padding: [50, 50] });
        }
    }
}

// ========================================
// Timeline Functionality
// ========================================
function initTimeline() {
    const slider = document.getElementById('timelineSlider');
    const currentDateDisplay = document.getElementById('currentDate');
    const markersContainer = document.getElementById('timelineMarkers');

    // Add markers for attacks on timeline
    addTimelineMarkers(markersContainer);

    // Slider input handler
    slider.addEventListener('input', (e) => {
        const value = parseFloat(e.target.value);

        // Update position indicator on the timeline (inside scaled container)
        const positionIndicator = document.getElementById('positionIndicator');
        positionIndicator.style.left = `${value}%`;

        const date = getDateFromSliderValue(value);
        state.selectedDate = date;

        // Auto-pan to keep selected date visible when zoomed
        if (state.zoomLevel > 0) {
            panToShowPosition(value);
        }

        // Find attacks on or near this date
        const attacks = findAttacksOnDate(date);

        // Display the actual attack date found
        if (attacks.length > 0) {
            const attackDate = new Date(attacks[0].date);
            currentDateDisplay.textContent = formatDate(attackDate);
            updateSelectedDateDisplay(attackDate, null, 'single');
        } else {
            currentDateDisplay.textContent = formatDate(date);
            updateSelectedDateDisplay(date, null, 'single');
        }

        showMarkers(attacks);
        updateAttacksList(attacks);
        updateStats(attacks);
    });

    // Initialize to start date
    slider.value = 0;
    const positionIndicator = document.getElementById('positionIndicator');
    positionIndicator.style.left = '0%';

    // Generate initial labels
    generateTimelineLabels();
}

// ========================================
// Timeline Zoom & Pan
// ========================================
function initTimelineZoom() {
    const zoomInBtn = document.getElementById('zoomIn');
    const zoomOutBtn = document.getElementById('zoomOut');
    const panLeftBtn = document.getElementById('panLeft');
    const panRightBtn = document.getElementById('panRight');
    const viewport = document.getElementById('timelineViewport');
    const minimapTrack = document.querySelector('.minimap-track');
    const minimapWindow = document.getElementById('minimapWindow');

    // Zoom in button
    zoomInBtn.addEventListener('click', () => {
        if (state.zoomLevel < state.maxZoom) {
            const centerYear = getVisibleCenterYear();
            state.zoomLevel++;
            centerOnYear(centerYear);
            updateTimelineZoom();
        }
    });

    // Zoom out button
    zoomOutBtn.addEventListener('click', () => {
        if (state.zoomLevel > state.minZoom) {
            const centerYear = getVisibleCenterYear();
            state.zoomLevel--;
            centerOnYear(centerYear);
            updateTimelineZoom();
        }
    });

    // Pan left button - move visible window left (earlier years)
    panLeftBtn.addEventListener('click', () => {
        const visibleYears = ZOOM_LEVELS[state.zoomLevel].years;
        const stepYears = Math.max(1, visibleYears); // Move by full visible width
        const stepPercent = (stepYears / TOTAL_YEARS) * 100;
        state.panOffset = Math.max(0, state.panOffset - stepPercent);
        updateTimelineZoom();
    });

    // Pan right button - move visible window right (later years)
    panRightBtn.addEventListener('click', () => {
        const visibleYears = ZOOM_LEVELS[state.zoomLevel].years;
        const stepYears = Math.max(1, visibleYears); // Move by full visible width
        const stepPercent = (stepYears / TOTAL_YEARS) * 100;
        const maxPan = getMaxPanOffset();
        state.panOffset = Math.min(maxPan, state.panOffset + stepPercent);
        updateTimelineZoom();
    });

    // Mouse wheel zoom
    viewport.addEventListener('wheel', (e) => {
        e.preventDefault();
        const centerYear = getVisibleCenterYear();

        if (e.deltaY < 0 && state.zoomLevel < state.maxZoom) {
            // Zoom in
            state.zoomLevel++;
            centerOnYear(centerYear);
            updateTimelineZoom();
        } else if (e.deltaY > 0 && state.zoomLevel > state.minZoom) {
            // Zoom out
            state.zoomLevel--;
            centerOnYear(centerYear);
            updateTimelineZoom();
        }
    });

    // Drag to pan (only when zoomed in)
    let isDragging = false;
    let startX = 0;
    let startPan = 0;

    // Use the container (not viewport) for drag events to avoid conflicts with slider
    const container = document.getElementById('timelineContainer');

    container.addEventListener('mousedown', (e) => {
        // Don't start drag if clicking on the slider
        if (e.target.tagName === 'INPUT') {
            return;
        }

        if (state.zoomLevel > 0) {
            isDragging = true;
            startX = e.clientX;
            startPan = state.panOffset;
            viewport.style.cursor = 'grabbing';
            container.classList.add('dragging');
            e.preventDefault();
        }
    });

    document.addEventListener('mousemove', (e) => {
        if (!isDragging) return;

        const viewportWidth = viewport.offsetWidth;
        const deltaX = startX - e.clientX;

        // Pan sensitivity: dragging full viewport = move by 100% of visible area
        // Multiply by 3 for faster panning
        const visiblePercent = (ZOOM_LEVELS[state.zoomLevel].years / TOTAL_YEARS) * 100;
        const panDelta = (deltaX / viewportWidth) * visiblePercent * 3;

        const maxPan = getMaxPanOffset();
        state.panOffset = Math.max(0, Math.min(maxPan, startPan + panDelta));
        updateTimelineZoom();
    });

    document.addEventListener('mouseup', () => {
        if (isDragging) {
            isDragging = false;
            viewport.style.cursor = state.zoomLevel > 0 ? 'grab' : 'default';
            container.classList.remove('dragging');
        }
        if (isMinimapDragging) {
            isMinimapDragging = false;
            minimapWindow.style.cursor = 'grab';
        }
    });

    // Minimap drag to navigate
    let isMinimapDragging = false;
    let minimapStartX = 0;
    let minimapStartPan = 0;

    minimapTrack.addEventListener('mousedown', (e) => {
        if (state.zoomLevel === 0) return;

        isMinimapDragging = true;
        minimapStartX = e.clientX;
        minimapStartPan = state.panOffset;
        minimapWindow.style.cursor = 'grabbing';
        e.preventDefault();

        // If clicking outside the window, jump to that position
        const rect = minimapTrack.getBoundingClientRect();
        const clickPercent = ((e.clientX - rect.left) / rect.width) * 100;
        const visiblePercent = (ZOOM_LEVELS[state.zoomLevel].years / TOTAL_YEARS) * 100;
        const maxPan = getMaxPanOffset();

        // Center the window on click position
        const newPan = clickPercent - (visiblePercent / 2);
        state.panOffset = Math.max(0, Math.min(maxPan, newPan));
        minimapStartPan = state.panOffset;
        updateTimelineZoom();
    });

    document.addEventListener('mousemove', (e) => {
        if (!isMinimapDragging) return;

        const rect = minimapTrack.getBoundingClientRect();
        const deltaX = e.clientX - minimapStartX;
        const deltaPercent = (deltaX / rect.width) * 100;

        const maxPan = getMaxPanOffset();
        state.panOffset = Math.max(0, Math.min(maxPan, minimapStartPan + deltaPercent));
        updateTimelineZoom();
    });

    updateTimelineZoom();
}

// Get the zoom scale factor (how many times wider the timeline is than viewport)
function getZoomScale() {
    return TOTAL_YEARS / ZOOM_LEVELS[state.zoomLevel].years;
}

// Get maximum pan offset (percentage of timeline)
// When zoomed, we can pan from 0% to (100% - visiblePercent)
function getMaxPanOffset() {
    const visiblePercent = (ZOOM_LEVELS[state.zoomLevel].years / TOTAL_YEARS) * 100;
    return Math.max(0, 100 - visiblePercent);
}

// Get the year at the center of the visible viewport
function getVisibleCenterYear() {
    const visiblePercent = (ZOOM_LEVELS[state.zoomLevel].years / TOTAL_YEARS) * 100;
    const centerPercent = state.panOffset + (visiblePercent / 2);
    return START_YEAR + (centerPercent / 100) * TOTAL_YEARS;
}

// Center the viewport on a specific year
function centerOnYear(year) {
    const visiblePercent = (ZOOM_LEVELS[state.zoomLevel].years / TOTAL_YEARS) * 100;
    const yearPercent = ((year - START_YEAR) / TOTAL_YEARS) * 100;

    // Calculate pan offset to center on this year
    state.panOffset = yearPercent - (visiblePercent / 2);

    // Clamp to valid range
    const maxPan = getMaxPanOffset();
    state.panOffset = Math.max(0, Math.min(maxPan, state.panOffset));
}

// Get the visible year range
function getVisibleYearRange() {
    const visiblePercent = (ZOOM_LEVELS[state.zoomLevel].years / TOTAL_YEARS) * 100;
    const startPercent = state.panOffset;
    const endPercent = startPercent + visiblePercent;

    return {
        startYear: START_YEAR + (startPercent / 100) * TOTAL_YEARS,
        endYear: START_YEAR + (endPercent / 100) * TOTAL_YEARS
    };
}

// Pan the timeline to show a specific position (0-100%)
function panToShowPosition(positionPercent) {
    const visiblePercent = (ZOOM_LEVELS[state.zoomLevel].years / TOTAL_YEARS) * 100;
    const margin = visiblePercent * 0.1; // 10% margin from edges

    const visibleStart = state.panOffset;
    const visibleEnd = state.panOffset + visiblePercent;

    // Check if position is outside visible area (with margin)
    if (positionPercent < visibleStart + margin) {
        // Pan left to show position
        state.panOffset = Math.max(0, positionPercent - margin);
        updateTimelineZoom();
    } else if (positionPercent > visibleEnd - margin) {
        // Pan right to show position
        const maxPan = getMaxPanOffset();
        state.panOffset = Math.min(maxPan, positionPercent - visiblePercent + margin);
        updateTimelineZoom();
    }
}

function updateTimelineZoom() {
    const container = document.getElementById('timelineContainer');
    const zoomLevelDisplay = document.getElementById('zoomLevel');
    const zoomInBtn = document.getElementById('zoomIn');
    const zoomOutBtn = document.getElementById('zoomOut');
    const panLeftBtn = document.getElementById('panLeft');
    const panRightBtn = document.getElementById('panRight');
    const viewport = document.getElementById('timelineViewport');
    const minimap = document.getElementById('timelineMinimap');
    const minimapWindow = document.getElementById('minimapWindow');

    const scale = getZoomScale();
    const zoomConfig = ZOOM_LEVELS[state.zoomLevel];

    // Container width is scale * 100% of viewport
    const widthPercent = scale * 100;

    // Translate container to show the correct portion
    // panOffset is 0-100% of timeline
    // translateX(%) is relative to the element's OWN width
    // To move by panOffset% of the viewport, we need: translateX = -panOffset / scale
    const translateX = -state.panOffset / scale;

    container.style.width = `${widthPercent}%`;
    container.style.transform = `translateX(${translateX}%)`;

    // Update zoom level display with visible year range
    if (state.zoomLevel > 0) {
        const range = getVisibleYearRange();
        const startYear = Math.floor(range.startYear);
        const endYear = Math.ceil(range.endYear);
        zoomLevelDisplay.textContent = `${startYear}-${endYear}`;
    } else {
        zoomLevelDisplay.textContent = zoomConfig.label;
    }

    // Update button states
    zoomInBtn.disabled = state.zoomLevel >= state.maxZoom;
    zoomOutBtn.disabled = state.zoomLevel <= state.minZoom;

    const maxPan = getMaxPanOffset();
    panLeftBtn.disabled = state.zoomLevel === 0 || state.panOffset <= 0.01;
    panRightBtn.disabled = state.zoomLevel === 0 || state.panOffset >= maxPan - 0.01;

    // Update cursor
    viewport.style.cursor = state.zoomLevel > 0 ? 'grab' : 'default';

    // Update minimap
    if (state.zoomLevel > 0) {
        minimap.classList.add('visible');
        const visiblePercent = (ZOOM_LEVELS[state.zoomLevel].years / TOTAL_YEARS) * 100;
        minimapWindow.style.left = `${state.panOffset}%`;
        minimapWindow.style.width = `${visiblePercent}%`;
    } else {
        minimap.classList.remove('visible');
    }

    // Regenerate labels based on zoom level
    generateTimelineLabels();
}

function generateTimelineLabels() {
    const labelsContainer = document.getElementById('timelineLabels');
    const trackContainer = document.querySelector('.timeline-track');
    labelsContainer.innerHTML = '';

    // Remove old tick marks
    trackContainer.querySelectorAll('.timeline-tick').forEach(t => t.remove());

    const monthNames = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun',
                        'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec'];

    // Different detail levels based on zoom
    switch (state.zoomLevel) {
        case 0:
            // Level 0: Show decades
            generateYearLabels(labelsContainer, 10, '0.7rem');
            generateYearTicks(trackContainer, 10, true);
            generateYearTicks(trackContainer, 5, false);
            break;
        case 1:
            // Level 1: Show every 2 years, ticks every year
            generateYearLabels(labelsContainer, 2, '0.65rem');
            generateYearTicks(trackContainer, 2, true);
            generateYearTicks(trackContainer, 1, false);
            break;
        case 2:
            // Level 2: Show every year, ticks every 6 months
            generateYearLabels(labelsContainer, 1, '0.65rem');
            generateYearTicks(trackContainer, 1, true);
            generateMonthTicks(trackContainer, 6, false);
            break;
        case 3:
            // Level 3: Show every year with quarters
            generateYearLabels(labelsContainer, 1, '0.6rem');
            generateQuarterLabels(labelsContainer, monthNames);
            generateYearTicks(trackContainer, 1, true);
            generateMonthTicks(trackContainer, 3, false);
            break;
        case 4:
            // Level 4: Show months
            generateMonthLabels(labelsContainer, monthNames);
            generateMonthTicks(trackContainer, 1, true);
            break;
    }
}

function generateYearLabels(container, interval, fontSize) {
    const firstLabel = Math.ceil(START_YEAR / interval) * interval;

    for (let year = firstLabel; year <= END_YEAR; year += interval) {
        const span = document.createElement('span');
        span.textContent = year;
        const position = ((year - START_YEAR) / TOTAL_YEARS) * 100;
        span.style.cssText = `position:absolute;left:${position}%;bottom:0;transform:translateX(-50%);font-size:${fontSize};`;
        container.appendChild(span);
    }

    // Add 1948 if not included
    if (firstLabel > START_YEAR) {
        const span = document.createElement('span');
        span.textContent = START_YEAR;
        span.style.cssText = `position:absolute;left:0%;bottom:0;transform:translateX(-50%);font-size:${fontSize};`;
        container.appendChild(span);
    }
}

function generateQuarterLabels(container, monthNames) {
    for (let year = START_YEAR; year <= END_YEAR; year++) {
        [3, 6, 9].forEach(month => {
            const span = document.createElement('span');
            span.textContent = monthNames[month];
            span.className = 'quarter-label';
            const yearPos = year - START_YEAR;
            const monthPos = month / 12;
            const position = ((yearPos + monthPos) / TOTAL_YEARS) * 100;
            span.style.cssText = `position:absolute;left:${position}%;bottom:0;transform:translateX(-50%);font-size:0.5rem;opacity:0.6;`;
            container.appendChild(span);
        });
    }
}

function generateMonthLabels(container, monthNames) {
    let currentDate = new Date(START_YEAR, 0, 1);
    const endDate = new Date(END_YEAR, 11, 31);

    while (currentDate <= endDate) {
        const span = document.createElement('span');
        const month = monthNames[currentDate.getMonth()];
        const year = String(currentDate.getFullYear()).slice(-2);
        span.textContent = currentDate.getMonth() === 0 ? currentDate.getFullYear() : `${month}`;
        span.className = currentDate.getMonth() === 0 ? 'year-label' : 'month-label';

        const yearPos = currentDate.getFullYear() - START_YEAR;
        const monthPos = currentDate.getMonth() / 12;
        const position = ((yearPos + monthPos) / TOTAL_YEARS) * 100;

        const isYear = currentDate.getMonth() === 0;
        span.style.cssText = `position:absolute;left:${position}%;bottom:0;transform:translateX(-50%);font-size:${isYear ? '0.6rem' : '0.5rem'};font-weight:${isYear ? '600' : '400'};opacity:${isYear ? '1' : '0.7'};`;
        container.appendChild(span);

        currentDate.setMonth(currentDate.getMonth() + 1);
    }
}

function generateYearTicks(trackContainer, interval, major) {
    const firstTick = Math.ceil(START_YEAR / interval) * interval;

    for (let year = firstTick; year <= END_YEAR; year += interval) {
        const tick = document.createElement('div');
        tick.className = `timeline-tick ${major ? 'major' : 'minor'}`;
        const position = ((year - START_YEAR) / TOTAL_YEARS) * 100;
        tick.style.left = `${position}%`;
        trackContainer.appendChild(tick);
    }
}

function generateMonthTicks(trackContainer, interval, major) {
    for (let year = START_YEAR; year <= END_YEAR; year++) {
        for (let month = 0; month < 12; month += interval) {
            if (month === 0 && major) continue; // Skip January for major ticks (already have year tick)
            const tick = document.createElement('div');
            tick.className = `timeline-tick ${major ? 'major' : 'minor'}`;
            const yearPos = year - START_YEAR;
            const monthPos = month / 12;
            const position = ((yearPos + monthPos) / TOTAL_YEARS) * 100;
            tick.style.left = `${position}%`;
            trackContainer.appendChild(tick);
        }
    }
}

function addTimelineMarkers(container) {
    // Group attacks by approximate position on timeline
    terrorAttacks.forEach(attack => {
        const date = new Date(attack.date);
        const position = getSliderValueFromDate(date);

        const marker = document.createElement('div');
        marker.className = 'timeline-marker';
        if (attack.killed >= 20) {
            marker.classList.add('major');
        }
        marker.style.left = `${position}%`;
        marker.title = `${attack.location} - ${formatDate(date)} (${attack.killed} killed)`;
        container.appendChild(marker);
    });
}

function getDateFromSliderValue(value) {
    const days = Math.floor((value / 100) * TOTAL_DAYS);
    const date = new Date(START_DATE);
    date.setDate(date.getDate() + days);
    return date;
}

function getSliderValueFromDate(date) {
    const days = Math.floor((date - START_DATE) / (1000 * 60 * 60 * 24));
    return (days / TOTAL_DAYS) * 100;
}

function findAttacksOnDate(date) {
    const dateStr = formatDateISO(date);
    const exactMatch = terrorAttacks.filter(attack => attack.date === dateStr);

    if (exactMatch.length > 0) {
        return exactMatch;
    }

    // Find nearest attack date
    let nearestAttack = null;
    let minDiff = Infinity;

    terrorAttacks.forEach(attack => {
        const attackDate = new Date(attack.date);
        const diff = Math.abs(attackDate - date);
        if (diff < minDiff) {
            minDiff = diff;
            nearestAttack = attack;
        }
    });

    if (nearestAttack) {
        // Return all attacks on that nearest date
        return terrorAttacks.filter(a => a.date === nearestAttack.date);
    }

    return [];
}

function findAttacksInRange(startDate, endDate) {
    return terrorAttacks.filter(attack => {
        const attackDate = new Date(attack.date);
        return attackDate >= startDate && attackDate <= endDate;
    });
}

// ========================================
// Range Controls
// ========================================
function initRangeControls() {
    const fromYear = document.getElementById('fromYear');
    const toYear = document.getElementById('toYear');
    const applyBtn = document.getElementById('applyRange');

    // Populate year dropdowns
    for (let year = 1948; year <= 2026; year++) {
        const optionFrom = document.createElement('option');
        optionFrom.value = year;
        optionFrom.textContent = year;
        fromYear.appendChild(optionFrom);

        const optionTo = document.createElement('option');
        optionTo.value = year;
        optionTo.textContent = year;
        toYear.appendChild(optionTo);
    }

    fromYear.value = 1948;
    toYear.value = 2026;

    applyBtn.addEventListener('click', applyDateRange);
}

function applyDateRange() {
    const fromMonth = document.getElementById('fromMonth').value;
    const fromYear = document.getElementById('fromYear').value;
    const toMonth = document.getElementById('toMonth').value;
    const toYear = document.getElementById('toYear').value;

    let startDate, endDate;

    if (fromMonth) {
        startDate = new Date(fromYear, parseInt(fromMonth) - 1, 1);
    } else {
        startDate = new Date(fromYear, 0, 1);
    }

    if (toMonth) {
        // Last day of the month
        endDate = new Date(toYear, parseInt(toMonth), 0);
    } else {
        endDate = new Date(toYear, 11, 31);
    }

    const attacks = findAttacksInRange(startDate, endDate);
    state.selectedAttacks = attacks;

    showMarkers(attacks);
    updateAttacksList(attacks);
    updateStats(attacks);
    updateSelectedDateDisplay(startDate, endDate, 'range');
}

// ========================================
// Mode Selector
// ========================================
function initModeSelector() {
    const modeButtons = document.querySelectorAll('.mode-btn');
    const singleDateMode = document.getElementById('singleDateMode');
    const rangeDateMode = document.getElementById('rangeDateMode');
    const areaMode = document.getElementById('areaMode');

    modeButtons.forEach(btn => {
        btn.addEventListener('click', () => {
            // Update active button
            modeButtons.forEach(b => b.classList.remove('active'));
            btn.classList.add('active');

            // Show corresponding mode
            const mode = btn.dataset.mode;
            state.currentMode = mode;

            singleDateMode.classList.toggle('hidden', mode !== 'single');
            rangeDateMode.classList.toggle('hidden', mode !== 'range');
            areaMode.classList.toggle('hidden', mode !== 'area');

            // Clear selections when switching modes
            clearSelection();

            // Update draw button state and enable/disable drawing
            const drawBtn = document.getElementById('drawArea');
            if (mode === 'area') {
                drawBtn.classList.add('active');
                enableDrawing();
            } else {
                drawBtn.classList.remove('active');
                disableDrawing();
            }
        });
    });
}

// ========================================
// Area Selection
// ========================================
function initAreaSelection() {
    const drawBtn = document.getElementById('drawArea');
    const clearBtn = document.getElementById('clearSelection');

    // Initialize Leaflet Draw
    state.drawControl = new L.Draw.Rectangle(state.map, {
        shapeOptions: {
            color: '#e94560',
            weight: 2,
            fillOpacity: 0.2,
            fillColor: '#e94560'
        }
    });

    // Handle draw created event
    state.map.on(L.Draw.Event.CREATED, function(e) {
        // Clear previous rectangle
        state.drawnItems.clearLayers();

        const layer = e.layer;
        state.drawnItems.addLayer(layer);

        const bounds = layer.getBounds();
        const attacksInArea = findAttacksInBounds(bounds);

        state.selectedAttacks = attacksInArea;
        showMarkers(attacksInArea);
        updateAttacksList(attacksInArea);
        updateStats(attacksInArea);
        updateSelectedDateDisplay(null, null, 'area', attacksInArea.length);

        // Re-enable drawing for next selection
        if (state.currentMode === 'area') {
            setTimeout(() => {
                state.drawControl.enable();
            }, 100);
        }
    });

    drawBtn.addEventListener('click', () => {
        if (state.currentMode !== 'area') {
            // Switch to area mode
            document.querySelector('[data-mode="area"]').click();
        } else {
            // Toggle drawing
            toggleDrawing();
        }
    });

    clearBtn.addEventListener('click', clearSelection);
}

function toggleDrawing() {
    if (state.isDrawing) {
        disableDrawing();
    } else {
        enableDrawing();
    }
}

function enableDrawing() {
    state.isDrawing = true;
    const drawBtn = document.getElementById('drawArea');
    drawBtn.classList.add('active');

    // Enable Leaflet Draw rectangle
    state.drawControl.enable();
}

function disableDrawing() {
    state.isDrawing = false;
    const drawBtn = document.getElementById('drawArea');
    drawBtn.classList.remove('active');

    // Disable Leaflet Draw
    if (state.drawControl) {
        state.drawControl.disable();
    }
}

function findAttacksInBounds(bounds) {
    return terrorAttacks.filter(attack => {
        const latLng = L.latLng(attack.coordinates[0], attack.coordinates[1]);
        return bounds.contains(latLng);
    });
}

function clearSelection() {
    state.drawnItems.clearLayers();
    state.selectedAttacks = [];
    state.markersLayer.clearLayers();
    updateAttacksList([]);
    updateStats([]);
    updateSelectedDateDisplay(null, null, 'none');
}

// ========================================
// Sidebar Updates
// ========================================
function updateAttacksList(attacks) {
    const container = document.getElementById('attacksList');

    if (attacks.length === 0) {
        container.innerHTML = `
            <div class="empty-state">
                <svg width="64" height="64" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1">
                    <circle cx="12" cy="12" r="10"/>
                    <path d="M12 6v6l4 2"/>
                </svg>
                <p>Select a date on the timeline, choose a date range, or draw an area on the map to view attack details.</p>
            </div>
        `;
        return;
    }

    // Sort by date (most recent first)
    const sortedAttacks = [...attacks].sort((a, b) => new Date(b.date) - new Date(a.date));

    container.innerHTML = sortedAttacks.map(attack => `
        <div class="attack-card" data-id="${attack.id}">
            <div class="attack-date">${formatDate(new Date(attack.date))}</div>
            <div class="attack-location">${attack.location}, ${attack.city}</div>
            <div class="attack-description">${attack.description}</div>
            <div class="attack-stats">
                <span class="attack-stat killed">
                    <svg width="16" height="16" viewBox="0 0 24 24" fill="currentColor">
                        <path d="M12 2C6.48 2 2 6.48 2 12s4.48 10 10 10 10-4.48 10-10S17.52 2 12 2z"/>
                    </svg>
                    ${attack.killed} killed
                </span>
                <span class="attack-stat wounded">
                    <svg width="16" height="16" viewBox="0 0 24 24" fill="currentColor">
                        <path d="M12 2C6.48 2 2 6.48 2 12s4.48 10 10 10 10-4.48 10-10S17.52 2 12 2z"/>
                    </svg>
                    ${attack.wounded} wounded
                </span>
            </div>
        </div>
    `).join('');

    // Add click handlers to cards
    container.querySelectorAll('.attack-card').forEach(card => {
        card.addEventListener('click', () => {
            const id = parseInt(card.dataset.id);
            const attack = attacks.find(a => a.id === id);
            if (attack) {
                selectAttack(attack);
                card.classList.add('active');
                // Remove active from others
                container.querySelectorAll('.attack-card').forEach(c => {
                    if (c !== card) c.classList.remove('active');
                });
            }
        });
    });
}

function selectAttack(attack) {
    // Pan to attack location
    state.map.setView(attack.coordinates, 14);

    // Open popup
    const markerData = state.markers.find(m => m.attack.id === attack.id);
    if (markerData && state.markersLayer.hasLayer(markerData.marker)) {
        markerData.marker.openPopup();
    }
}

function updateStats(attacks) {
    const totalAttacks = attacks.length;
    const totalKilled = attacks.reduce((sum, a) => sum + a.killed, 0);
    const totalWounded = attacks.reduce((sum, a) => sum + a.wounded, 0);

    animateCounter('totalAttacks', totalAttacks);
    animateCounter('totalKilled', totalKilled);
    animateCounter('totalWounded', totalWounded);
}

function animateCounter(elementId, targetValue) {
    const element = document.getElementById(elementId);
    const currentValue = parseInt(element.textContent) || 0;
    const duration = 500;
    const steps = 30;
    const increment = (targetValue - currentValue) / steps;

    let step = 0;
    const timer = setInterval(() => {
        step++;
        if (step >= steps) {
            element.textContent = targetValue.toLocaleString();
            clearInterval(timer);
        } else {
            element.textContent = Math.round(currentValue + (increment * step)).toLocaleString();
        }
    }, duration / steps);
}

function updateSelectedDateDisplay(startDate, endDate, mode, count) {
    const display = document.getElementById('selectedDateDisplay');

    switch (mode) {
        case 'single':
            display.textContent = formatDate(startDate);
            break;
        case 'range':
            display.textContent = `${formatDate(startDate)} - ${formatDate(endDate)}`;
            break;
        case 'area':
            display.textContent = `Selected area: ${count} attacks`;
            break;
        default:
            display.textContent = 'Select a date or range';
    }
}

// ========================================
// Utility Functions
// ========================================
function formatDate(date) {
    const options = { year: 'numeric', month: 'long', day: 'numeric' };
    return date.toLocaleDateString('en-US', options);
}

function formatDateISO(date) {
    const year = date.getFullYear();
    const month = String(date.getMonth() + 1).padStart(2, '0');
    const day = String(date.getDate()).padStart(2, '0');
    return `${year}-${month}-${day}`;
}

// ========================================
// Keyboard Shortcuts
// ========================================
document.addEventListener('keydown', (e) => {
    if (state.currentMode === 'single') {
        const slider = document.getElementById('timelineSlider');
        let value = parseInt(slider.value);

        if (e.key === 'ArrowRight') {
            slider.value = Math.min(100, value + 0.1);
            slider.dispatchEvent(new Event('input'));
        } else if (e.key === 'ArrowLeft') {
            slider.value = Math.max(0, value - 0.1);
            slider.dispatchEvent(new Event('input'));
        }
    }

    if (e.key === 'Escape') {
        clearSelection();
        disableDrawing();
    }
});

// ========================================
// Window Resize Handler
// ========================================
window.addEventListener('resize', () => {
    state.map.invalidateSize();
});
