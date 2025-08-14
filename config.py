# config.py
"""Configuration settings for the Facebook Ads scraper"""

import os

class Config:
    # File paths
    DEFAULT_KEYWORDS_FILE = "main_input.txt"
    OUTPUT_DIR = "scraped_data"
    
    # Scraping settings
    MAX_STALLS = 3
    SCROLL_WAIT_TIME = 2
    LOAD_WAIT_TIME = 5
    
    # Primary selectors
    AD_WRAPPER_SELECTOR = ".xrvj5dj > div"
    LIBRARY_ID_SELECTOR = ".x1rg5ohu span.xw23nyj"
    START_DATE_SELECTOR = "div.x3nfvp2:nth-of-type(3) span"
    CATEGORY_SELECTOR = ".xb2kyzz div._4ik4"
    PAGE_NAME_SELECTOR = "span.x108nfp6.x1fvot60"
    PAGE_IMAGE_LINK_SELECTOR = "a"
    AD_DESCRIPTION_SELECTOR = ".x8t9es0 div ._4ik4 span"
    MEDIA_CONTAINER_SELECTOR = "div._7jyg"
    
    # Enhanced CTA and URL selectors
    CTA_SELECTORS = [
        "[role='button'] span",
        "a[role='button'] span", 
        ".x1i10hfl span",
        "div[role='button'] span",
        "button span",
        "[data-testid*='cta'] span",
        ".x1h6gzvc div.x8t9es0",  # Original selector as fallback
    ]
    
    # Destination URL selectors
    DESTINATION_URL_SELECTORS = [
        "a[href*='facebook.com/tr/']",  # Facebook tracking URLs
        "a[href*='l.facebook.com']",   # Facebook redirect URLs
        "a[href*='http']",             # Direct URLs
        "a[target='_blank']",          # External links
        "[data-lynx-uri]",             # Lynx tracking attribute
    ]
    
    # Ad format detection selectors
    AD_FORMAT_SELECTORS = {
        'carousel': [
            "[data-testid='carousel']",
            ".carousel",
            "[aria-label*='carousel']",
            "div[role='img'] + div[role='img']",  # Multiple images
        ],
        'video': [
            "video",
            "[data-testid='video']", 
            ".video-player",
            "[aria-label*='video']",
        ],
        'collection': [
            "[data-testid='collection']",
            ".collection",
            "[aria-label*='collection']",
        ],
        'single_image': [
            "img[src*='scontent']",  # Single Facebook image
        ]
    }
    
    # Ad spend/budget selectors
    AD_SPEND_SELECTORS = [
        "span:contains('$')",
        "[data-testid*='spend']",
        "[data-testid*='budget']", 
        "span[title*='$']",
        ".spend-info",
        "div:contains('Spending')",
    ]
    
    # Ad placement selectors
    PLACEMENT_SELECTORS = [
        "[data-testid='placement']",
        "span:contains('Facebook')",
        "span:contains('Instagram')", 
        "span:contains('Messenger')",
        "span:contains('Audience Network')",
        ".placement-info",
        "[aria-label*='platform']",
    ]
    
    # Enhanced selectors for geographical and targeting data
    ADVERTISER_INFO_SELECTOR = ".x1i10hfl.x1qjc9v5"
    AUDIENCE_SIZE_SELECTOR = ".x193iq5w span"
    REACH_SELECTOR = ".x1i10hfl span.x1lliihq"
    IMPRESSIONS_SELECTOR = "span[data-testid='impressions']"
    TARGET_AUDIENCE_SELECTOR = ".x1lliihq.x1plvlek"
    LOCATION_TARGETING_SELECTOR = ".x1lliihq span[title*='Location']"
    AGE_TARGETING_SELECTOR = "span[title*='Age']"
    GENDER_TARGETING_SELECTOR = "span[title*='Gender']"
    
    # Alternative selectors to try if primary ones fail
    FALLBACK_SELECTORS = {
        'targeting_info': [
            ".x1lliihq.x1plvlek.xryxfnj span",
            "div[data-testid='targeting-info'] span",
            ".x1i10hfl .x1lliihq span",
        ],
        'location_info': [
            "span[title*='location']",
            "span[title*='Location']",
            "div[data-testid='location'] span",
            ".x1lliihq span:contains('location')",
        ],
        'audience_info': [
            "div[data-testid='audience'] span",
            "span[title*='audience']",
            "span[title*='Audience']",
        ],
        'cta_buttons': [
            "a[role='link'] span",
            ".cta-button",
            "[data-testid*='button'] span",
            "div[tabindex='0'] span",
        ],
        'external_links': [
            "a[href^='http']:not([href*='facebook.com'])",
            "a[href*='fbclid']",
            "a[rel='noopener']",
        ]
    }
    
    # Media file extensions
    IMAGE_EXTENSIONS = {'.jpg', '.jpeg', '.png', '.gif', '.webp', '.svg', '.bmp', '.ico', '.tiff'}
    VIDEO_EXTENSIONS = {'.mp4', '.avi', '.mov', '.wmv', '.flv', '.webm', '.mkv', '.m4v'}
    AUDIO_EXTENSIONS = {'.mp3', '.wav', '.ogg', '.m4a', '.aac', '.flac', '.wma'}

    # Common country codes for reference
    COUNTRY_CODES = {
        # North America
        'US': 'United States',
        'CA': 'Canada',
        'MX': 'Mexico',
        'GT': 'Guatemala',
        'BZ': 'Belize',
        'SV': 'El Salvador',
        'HN': 'Honduras',
        'NI': 'Nicaragua',
        'CR': 'Costa Rica',
        'PA': 'Panama',
        
        # South America
        'BR': 'Brazil',
        'AR': 'Argentina',
        'CL': 'Chile',
        'CO': 'Colombia',
        'PE': 'Peru',
        'VE': 'Venezuela',
        'EC': 'Ecuador',
        'BO': 'Bolivia',
        'PY': 'Paraguay',
        'UY': 'Uruguay',
        'GY': 'Guyana',
        'SR': 'Suriname',
        'GF': 'French Guiana',
        
        # Europe
        'UK': 'United Kingdom',
        'GB': 'Great Britain',
        'DE': 'Germany',
        'FR': 'France',
        'IT': 'Italy',
        'ES': 'Spain',
        'PT': 'Portugal',
        'NL': 'Netherlands',
        'BE': 'Belgium',
        'CH': 'Switzerland',
        'AT': 'Austria',
        'SE': 'Sweden',
        'NO': 'Norway',
        'DK': 'Denmark',
        'FI': 'Finland',
        'IE': 'Ireland',
        'PL': 'Poland',
        'CZ': 'Czech Republic',
        'SK': 'Slovakia',
        'HU': 'Hungary',
        'RO': 'Romania',
        'BG': 'Bulgaria',
        'HR': 'Croatia',
        'SI': 'Slovenia',
        'EE': 'Estonia',
        'LV': 'Latvia',
        'LT': 'Lithuania',
        'GR': 'Greece',
        'CY': 'Cyprus',
        'MT': 'Malta',
        'LU': 'Luxembourg',
        'IS': 'Iceland',
        'RU': 'Russia',
        'UA': 'Ukraine',
        'BY': 'Belarus',
        'MD': 'Moldova',
        'RS': 'Serbia',
        'ME': 'Montenegro',
        'BA': 'Bosnia and Herzegovina',
        'MK': 'North Macedonia',
        'AL': 'Albania',
        'XK': 'Kosovo',
        
        # Asia-Pacific
        'CN': 'China',
        'JP': 'Japan',
        'KR': 'South Korea',
        'IN': 'India',
        'ID': 'Indonesia',
        'TH': 'Thailand',
        'VN': 'Vietnam',
        'PH': 'Philippines',
        'MY': 'Malaysia',
        'SG': 'Singapore',
        'TW': 'Taiwan',
        'HK': 'Hong Kong',
        'MO': 'Macau',
        'KH': 'Cambodia',
        'LA': 'Laos',
        'MM': 'Myanmar',
        'BN': 'Brunei',
        'TL': 'East Timor',
        'PK': 'Pakistan',
        'BD': 'Bangladesh',
        'LK': 'Sri Lanka',
        'MV': 'Maldives',
        'NP': 'Nepal',
        'BT': 'Bhutan',
        'AF': 'Afghanistan',
        'MN': 'Mongolia',
        'KZ': 'Kazakhstan',
        'UZ': 'Uzbekistan',
        'KG': 'Kyrgyzstan',
        'TJ': 'Tajikistan',
        'TM': 'Turkmenistan',
        'AU': 'Australia',
        'NZ': 'New Zealand',
        'FJ': 'Fiji',
        'PG': 'Papua New Guinea',
        'SB': 'Solomon Islands',
        'VU': 'Vanuatu',
        'NC': 'New Caledonia',
        'PF': 'French Polynesia',
        'WS': 'Samoa',
        'TO': 'Tonga',
        'KI': 'Kiribati',
        'TV': 'Tuvalu',
        'NR': 'Nauru',
        'PW': 'Palau',
        'FM': 'Micronesia',
        'MH': 'Marshall Islands',
        
        # Middle East
        'AE': 'United Arab Emirates',
        'SA': 'Saudi Arabia',
        'IR': 'Iran',
        'IQ': 'Iraq',
        'IL': 'Israel',
        'PS': 'Palestine',
        'JO': 'Jordan',
        'LB': 'Lebanon',
        'SY': 'Syria',
        'TR': 'Turkey',
        'YE': 'Yemen',
        'OM': 'Oman',
        'QA': 'Qatar',
        'BH': 'Bahrain',
        'KW': 'Kuwait',
        'GE': 'Georgia',
        'AM': 'Armenia',
        'AZ': 'Azerbaijan',
        
        # Africa
        'EG': 'Egypt',
        'LY': 'Libya',
        'TN': 'Tunisia',
        'DZ': 'Algeria',
        'MA': 'Morocco',
        'SD': 'Sudan',
        'SS': 'South Sudan',
        'ET': 'Ethiopia',
        'ER': 'Eritrea',
        'DJ': 'Djibouti',
        'SO': 'Somalia',
        'KE': 'Kenya',
        'UG': 'Uganda',
        'TZ': 'Tanzania',
        'RW': 'Rwanda',
        'BI': 'Burundi',
        'ZA': 'South Africa',
        'NA': 'Namibia',
        'BW': 'Botswana',
        'ZW': 'Zimbabwe',
        'ZM': 'Zambia',
        'MW': 'Malawi',
        'MZ': 'Mozambique',
        'MG': 'Madagascar',
        'MU': 'Mauritius',
        'SC': 'Seychelles',
        'KM': 'Comoros',
        'AO': 'Angola',
        'CD': 'Democratic Republic of the Congo',
        'CG': 'Republic of the Congo',
        'CF': 'Central African Republic',
        'TD': 'Chad',
        'CM': 'Cameroon',
        'GQ': 'Equatorial Guinea',
        'GA': 'Gabon',
        'ST': 'São Tomé and Príncipe',
        'GH': 'Ghana',
        'TG': 'Togo',
        'BJ': 'Benin',
        'NG': 'Nigeria',
        'NE': 'Niger',
        'BF': 'Burkina Faso',
        'ML': 'Mali',
        'SN': 'Senegal',
        'MR': 'Mauritania',
        'GW': 'Guinea-Bissau',
        'GN': 'Guinea',
        'SL': 'Sierra Leone',
        'LR': 'Liberia',
        'CI': 'Côte d\'Ivoire',
        'CV': 'Cape Verde',
        'GM': 'Gambia',
        'LS': 'Lesotho',
        'SZ': 'Eswatini'
    }

