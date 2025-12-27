/**
 * Data Loader - Fetches attack data from JSON file
 */

let terrorAttacks = [];
let attackTypes = [];
let majorCities = {};

async function loadData() {
    try {
        const response = await fetch('data.json');
        const data = await response.json();

        terrorAttacks = data.attacks;
        majorCities = data.locationIndex || {};

        // Extract unique attack types from attacks
        const types = new Set();
        terrorAttacks.forEach(attack => {
            if (attack.type) types.add(attack.type);
        });
        attackTypes = Array.from(types);

        // Make available globally
        window.terrorAttacks = terrorAttacks;
        window.attackTypes = attackTypes;
        window.majorCities = majorCities;
        window.attackMetadata = data.metadata;

        return data;
    } catch (error) {
        console.error('Error loading data:', error);
        return null;
    }
}

// Export loader
window.loadData = loadData;
