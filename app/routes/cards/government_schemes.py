from flask import Blueprint, render_template

schemes_bp = Blueprint('schemes_bp', __name__)

@schemes_bp.route('/government-schemes')
def government_schemes():
    schemes = [
        {
            'name': 'Ayushman Bharat - Pradhan Mantri Jan Arogya Yojana (PM-JAY)',
            'description': 'Free health insurance coverage of Rs. 5 lakhs per family per year for secondary and tertiary care hospitalization',
            'eligibility': 'Bottom 40% poor and vulnerable population based on SECC database',
            'link': 'https://pmjay.gov.in/',
            'icon': '🏥',
            'benefits': ['Cashless treatment', 'Covers 1,393 procedures', 'Pan-India coverage']
        },
        {
            'name': 'Pradhan Mantri Suraksha Bima Yojana (PMSBY)',
            'description': 'Accidental death and disability cover of Rs. 2 lakhs at premium of Rs. 12 per year',
            'eligibility': 'All citizens aged 18-70 years with savings bank account',
            'link': 'https://www.india.gov.in/spotlight/pradhan-mantri-suraksha-bima-yojana',
            'icon': '🛡️',
            'benefits': ['Low premium', 'Easy enrollment', 'Renewable annually']
        },
        {
            'name': 'Rashtriya Swasthya Bima Yojana (RSBY)',
            'description': 'Health insurance coverage for BPL families up to Rs. 30,000 per annum',
            'eligibility': 'BPL families identified by state governments',
            'link': 'https://www.india.gov.in/rashtriya-swasthya-bima-yojana-rsby',
            'icon': '💊',
            'benefits': ['Smart card based', 'Cashless facility', 'Covers entire family']
        },
        {
            'name': 'Janani Suraksha Yojana (JSY)',
            'description': 'Cash assistance for pregnant women for institutional delivery',
            'eligibility': 'All pregnant women delivering in government health centres',
            'link': 'https://nhm.gov.in/index1.php?lang=1&level=3&sublinkid=841&lid=309',
            'icon': '🤰',
            'benefits': ['Cash incentive', 'Free delivery', 'Post-natal care']
        },
        {
            'name': 'National Health Mission (NHM)',
            'description': 'Comprehensive primary healthcare services in rural and urban areas',
            'eligibility': 'All citizens, focus on rural and vulnerable populations',
            'link': 'https://nhm.gov.in/',
            'icon': '🏨',
            'benefits': ['Free medicines', 'Free diagnostics', 'Emergency services']
        },
        {
            'name': 'Pradhan Mantri Matru Vandana Yojana (PMMVY)',
            'description': 'Cash incentive of Rs. 5,000 for pregnant and lactating mothers',
            'eligibility': 'All pregnant women and lactating mothers (first living child)',
            'link': 'https://wcd.nic.in/schemes/pradhan-mantri-matru-vandana-yojana',
            'icon': '👶',
            'benefits': ['Direct benefit transfer', 'Nutrition support', 'Wage compensation']
        },
        {
            'name': 'Atal Pension Yojana (APY)',
            'description': 'Pension scheme with guaranteed minimum pension from Rs. 1,000 to Rs. 5,000 per month',
            'eligibility': 'All citizens aged 18-40 years',
            'link': 'https://npscra.nsdl.co.in/atal-pension-yojana.php',
            'icon': '👴',
            'benefits': ['Government co-contribution', 'Pension guarantee', 'Spouse pension']
        },
        {
            'name': 'Mission Indradhanush',
            'description': 'Universal immunization programme for children and pregnant women',
            'eligibility': 'Children and pregnant women in targeted areas',
            'link': 'https://www.nhp.gov.in/mission-indradhanush1_pg',
            'icon': '💉',
            'benefits': ['Free vaccines', 'Mobile units', 'Complete immunization']
        }
    ]
    
    return render_template('cards/government_schemes.html', schemes=schemes)