"""
🚀 Advanced Click Tracker with Real-time Analytics
Features: Realtime stats, Interactive maps, Device detection, Email alerts
"""

from flask import Flask, request, redirect, jsonify, render_template_string, Response
import sqlite3
import secrets
import json
import requests
from datetime import datetime, timedelta
from user_agents import parse
from flask_cors import CORS
import threading
import time

app = Flask(__name__)
CORS(app)

# ========== DATABASE SETUP ==========
def init_db():
    """Initialize SQLite database with memory for demo (use external DB in production)"""
    conn = sqlite3.connect(':memory:', check_same_thread=False)
    c = conn.cursor()
    
    # Links table
    c.execute('''CREATE TABLE links (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_email TEXT,
        original_url TEXT NOT NULL,
        track_code TEXT UNIQUE NOT NULL,
        campaign_name TEXT DEFAULT 'General',
        is_active BOOLEAN DEFAULT 1,
        created_at DATETIME DEFAULT CURRENT_TIMESTAMP
    )''')
    
    # Clicks table
    c.execute('''CREATE TABLE clicks (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        track_code TEXT NOT NULL,
        ip_address TEXT,
        country TEXT,
        city TEXT,
        region TEXT,
        timezone TEXT,
        browser TEXT,
        browser_version TEXT,
        os TEXT,
        os_version TEXT,
        device_type TEXT,
        device_brand TEXT,
        is_mobile BOOLEAN,
        is_tablet BOOLEAN,
        is_bot BOOLEAN,
        screen_size TEXT,
        language TEXT,
        referrer TEXT,
        referrer_domain TEXT,
        utm_source TEXT,
        utm_medium TEXT,
        utm_campaign TEXT,
        click_time DATETIME DEFAULT CURRENT_TIMESTAMP
    )''')
    
    # Sample data for demo
    sample_urls = [
        ('https://example.com', 'SUMMER2024', 'Summer Sale Campaign'),
        ('https://myproduct.com', 'WELCOME10', 'Welcome Offer'),
        ('https://newsletter.site', 'NEWSLETTER', 'Email Newsletter')
    ]
    
    for url, code, campaign in sample_urls:
        c.execute('INSERT INTO links (original_url, track_code, campaign_name) VALUES (?, ?, ?)', 
                  (url, code, campaign))
    
    conn.commit()
    return conn

DB = init_db()

# ========== MODERN WEB INTERFACE ==========
def get_homepage():
    """Generate a modern dashboard homepage"""
    return '''
    <!DOCTYPE html>
    <html lang="en">
    <head>
        <meta charset="UTF-8">
        <meta name="viewport" content="width=device-width, initial-scale=1.0">
        <title>🚀 ClickTrack Pro - Advanced Link Analytics</title>
        <script src="https://cdn.tailwindcss.com"></script>
        <script src="https://cdn.jsdelivr.net/npm/chart.js"></script>
        <link rel="stylesheet" href="https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.4.0/css/all.min.css">
        <style>
            @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&display=swap');
            body { font-family: 'Inter', sans-serif; }
            .gradient-bg { background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); }
            .card-hover { transition: transform 0.3s ease, box-shadow 0.3s ease; }
            .card-hover:hover { transform: translateY(-5px); box-shadow: 0 20px 40px rgba(0,0,0,0.1); }
            .pulse { animation: pulse 2s infinite; }
            @keyframes pulse { 0% { opacity: 1; } 50% { opacity: 0.7; } 100% { opacity: 1; } }
        </style>
    </head>
    <body class="bg-gray-50">
        <!-- Navigation -->
        <nav class="bg-white shadow-lg">
            <div class="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
                <div class="flex justify-between h-16">
                    <div class="flex items-center">
                        <div class="flex-shrink-0 flex items-center">
                            <i class="fas fa-chart-line text-purple-600 text-2xl mr-3"></i>
                            <span class="text-xl font-bold text-gray-900">ClickTrack Pro</span>
                        </div>
                    </div>
                    <div class="flex items-center space-x-4">
                        <a href="#dashboard" class="text-gray-700 hover:text-purple-600 px-3 py-2">Dashboard</a>
                        <a href="#create" class="text-gray-700 hover:text-purple-600 px-3 py-2">Create Link</a>
                        <a href="#stats" class="bg-purple-600 text-white px-4 py-2 rounded-lg hover:bg-purple-700">Live Demo</a>
                    </div>
                </div>
            </div>
        </nav>

        <!-- Hero Section -->
        <div class="gradient-bg text-white">
            <div class="max-w-7xl mx-auto px-4 py-24 sm:px-6 lg:px-8">
                <div class="text-center">
                    <h1 class="text-5xl font-bold mb-6">Track Every Click Like Never Before</h1>
                    <p class="text-xl mb-10 opacity-90">Advanced analytics, real-time maps, device detection, and automated alerts for your marketing links.</p>
                    <div class="flex justify-center space-x-4">
                        <a href="#create" class="bg-white text-purple-700 px-8 py-3 rounded-lg font-semibold hover:bg-gray-100">
                            <i class="fas fa-plus mr-2"></i> Create Tracking Link
                        </a>
                        <a href="#demo" class="border-2 border-white px-8 py-3 rounded-lg font-semibold hover:bg-white hover:text-purple-700">
                            <i class="fas fa-play mr-2"></i> Live Demo
                        </a>
                    </div>
                </div>
            </div>
        </div>

        <!-- Features Grid -->
        <div class="max-w-7xl mx-auto px-4 py-16 sm:px-6 lg:px-8" id="dashboard">
            <h2 class="text-3xl font-bold text-center mb-12">Why ClickTrack Pro?</h2>
            <div class="grid md:grid-cols-3 gap-8">
                <div class="bg-white p-8 rounded-xl shadow-md card-hover">
                    <div class="w-14 h-14 bg-purple-100 rounded-lg flex items-center justify-center mb-6">
                        <i class="fas fa-map-marked-alt text-purple-600 text-2xl"></i>
                    </div>
                    <h3 class="text-xl font-bold mb-3">Interactive Heat Maps</h3>
                    <p class="text-gray-600">Visualize clicks on world maps with real-time heat layers showing geographical distribution.</p>
                </div>
                <div class="bg-white p-8 rounded-xl shadow-md card-hover">
                    <div class="w-14 h-14 bg-blue-100 rounded-lg flex items-center justify-center mb-6">
                        <i class="fas fa-robot text-blue-600 text-2xl"></i>
                    </div>
                    <h3 class="text-xl font-bold mb-3">Bot & Device Detection</h3>
                    <p class="text-gray-600">Automatically identify bots, mobile devices, tablets with detailed technical specifications.</p>
                </div>
                <div class="bg-white p-8 rounded-xl shadow-md card-hover">
                    <div class="w-14 h-14 bg-green-100 rounded-lg flex items-center justify-center mb-6">
                        <i class="fas fa-bell text-green-600 text-2xl"></i>
                    </div>
                    <h3 class="text-xl font-bold mb-3">Smart Alerts</h3>
                    <p class="text-gray-600">Get email notifications when clicks spike or when specific countries show high activity.</p>
                </div>
            </div>
        </div>

        <!-- Create Link Section -->
        <div class="bg-gray-100 py-16" id="create">
            <div class="max-w-3xl mx-auto px-4 sm:px-6 lg:px-8">
                <div class="bg-white rounded-2xl shadow-xl p-8">
                    <h2 class="text-3xl font-bold mb-6">Create Your Tracking Link</h2>
                    <div class="space-y-6">
                        <div>
                            <label class="block text-sm font-medium text-gray-700 mb-2">Destination URL</label>
                            <input type="url" id="originalUrl" placeholder="https://your-website.com/product" 
                                   class="w-full px-4 py-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-purple-500 focus:border-transparent">
                        </div>
                        <div>
                            <label class="block text-sm font-medium text-gray-700 mb-2">Campaign Name</label>
                            <input type="text" id="campaignName" placeholder="Summer Sale 2024" 
                                   class="w-full px-4 py-3 border border-gray-300 rounded-lg">
                        </div>
                        <button onclick="createTrackingLink()" class="w-full gradient-bg text-white py-3 rounded-lg font-semibold hover:opacity-90">
                            <i class="fas fa-magic mr-2"></i> Generate Smart Tracking Link
                        </button>
                    </div>
                    <div id="linkResult" class="mt-8 hidden">
                        <div class="bg-green-50 border border-green-200 rounded-lg p-6">
                            <div class="flex items-center mb-4">
                                <i class="fas fa-check-circle text-green-600 text-2xl mr-3"></i>
                                <h3 class="text-xl font-bold">Your Tracking Link is Ready!</h3>
                            </div>
                            <div class="bg-white p-4 rounded border mb-4">
                                <code id="trackingLink" class="text-lg break-all"></code>
                            </div>
                            <button onclick="copyToClipboard()" class="bg-gray-800 text-white px-6 py-2 rounded-lg mr-3">
                                <i class="fas fa-copy mr-2"></i> Copy Link
                            </button>
                            <button onclick="testLink()" class="border border-gray-300 px-6 py-2 rounded-lg">
                                <i class="fas fa-play mr-2"></i> Test Click
                            </button>
                        </div>
                    </div>
                </div>
            </div>
        </div>

        <!-- Live Demo Section -->
        <div class="max-w-7xl mx-auto px-4 py-16 sm:px-6 lg:px-8" id="demo">
            <h2 class="text-3xl font-bold text-center mb-12">Live Demo Dashboard</h2>
            <div class="grid lg:grid-cols-2 gap-8 mb-12">
                <!-- Stats Cards -->
                <div class="space-y-6">
                    <div class="bg-white rounded-xl shadow-md p-6">
                        <h3 class="text-lg font-semibold mb-4">Sample Tracking Links</h3>
                        <div class="space-y-4">
                            <div class="flex justify-between items-center p-3 bg-gray-50 rounded-lg">
                                <div>
                                    <div class="font-medium">Summer Sale Campaign</div>
                                    <div class="text-sm text-gray-500">https://example.com</div>
                                </div>
                                <a href="/t/SUMMER2024" target="_blank" class="text-purple-600 hover:text-purple-800">
                                    <i class="fas fa-external-link-alt"></i> Test
                                </a>
                            </div>
                            <div class="flex justify-between items-center p-3 bg-gray-50 rounded-lg">
                                <div>
                                    <div class="font-medium">Welcome Offer</div>
                                    <div class="text-sm text-gray-500">https://myproduct.com</div>
                                </div>
                                <a href="/t/WELCOME10" target="_blank" class="text-purple-600 hover:text-purple-800">
                                    <i class="fas fa-external-link-alt"></i> Test
                                </a>
                            </div>
                        </div>
                    </div>
                    
                    <div class="bg-white rounded-xl shadow-md p-6">
                        <h3 class="text-lg font-semibold mb-4">Real-time Stats</h3>
                        <div class="grid grid-cols-2 gap-4">
                            <div class="text-center p-4 bg-blue-50 rounded-lg">
                                <div class="text-3xl font-bold text-blue-600" id="totalClicks">0</div>
                                <div class="text-sm text-gray-600">Total Clicks</div>
                            </div>
                            <div class="text-center p-4 bg-green-50 rounded-lg">
                                <div class="text-3xl font-bold text-green-600" id="uniqueCountries">0</div>
                                <div class="text-sm text-gray-600">Countries</div>
                            </div>
                        </div>
                    </div>
                </div>
                
                <!-- Live Click Feed -->
                <div class="bg-white rounded-xl shadow-md p-6">
                    <div class="flex justify-between items-center mb-6">
                        <h3 class="text-lg font-semibold">Live Click Feed <span class="pulse text-green-600 ml-2">●</span></h3>
                        <button onclick="refreshStats()" class="text-gray-500 hover:text-gray-700">
                            <i class="fas fa-sync-alt"></i>
                        </button>
                    </div>
                    <div class="space-y-3 max-h-80 overflow-y-auto" id="liveFeed">
                        <!-- Live clicks will appear here -->
                    </div>
                </div>
            </div>
            
            <!-- Charts Section -->
            <div class="bg-white rounded-xl shadow-md p-6">
                <h3 class="text-lg font-semibold mb-6">Analytics Dashboard</h3>
                <div class="grid md:grid-cols-2 gap-8">
                    <div>
                        <canvas id="countryChart" height="250"></canvas>
                    </div>
                    <div>
                        <canvas id="deviceChart" height="250"></canvas>
                    </div>
                </div>
            </div>
        </div>

        <!-- Footer -->
        <footer class="bg-gray-900 text-white py-12">
            <div class="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
                <div class="text-center">
                    <div class="flex justify-center mb-6">
                        <i class="fas fa-chart-line text-3xl text-purple-400 mr-3"></i>
                        <span class="text-2xl font-bold">ClickTrack Pro</span>
                    </div>
                    <p class="text-gray-400 mb-8">Advanced link tracking with real-time analytics</p>
                    <div class="flex justify-center space-x-6">
                        <a href="https://github.com" class="text-gray-400 hover:text-white">
                            <i class="fab fa-github text-xl"></i>
                        </a>
                        <a href="https://twitter.com" class="text-gray-400 hover:text-white">
                            <i class="fab fa-twitter text-xl"></i>
                        </a>
                        <a href="#" class="text-gray-400 hover:text-white">
                            <i class="fas fa-envelope text-xl"></i>
                        </a>
                    </div>
                </div>
            </div>
        </footer>

        <script>
            // Live Stats Updater
            async function updateLiveStats() {
                const response = await fetch('/api/overview');
                const data = await response.json();
                
                document.getElementById('totalClicks').textContent = data.total_clicks.toLocaleString();
                document.getElementById('uniqueCountries').textContent = data.unique_countries;
                
                // Update live feed
                const feed = document.getElementById('liveFeed');
                feed.innerHTML = data.recent_clicks.map(click => `
                    <div class="flex items-center p-3 border-b">
                        <div class="w-8 h-8 rounded-full bg-purple-100 flex items-center justify-center mr-3">
                            <i class="fas fa-${click.device === 'Mobile' ? 'mobile-alt' : 'laptop'} text-purple-600"></i>
                        </div>
                        <div class="flex-1">
                            <div class="font-medium">${click.country || 'Unknown'}</div>
                            <div class="text-sm text-gray-500">${click.browser} • ${click.device}</div>
                        </div>
                        <div class="text-sm text-gray-500">${new Date(click.time).toLocaleTimeString()}</div>
                    </div>
                `).join('');
                
                // Update charts
                updateCharts(data);
            }
            
            function updateCharts(data) {
                // Country chart
                const countryCtx = document.getElementById('countryChart').getContext('2d');
                new Chart(countryCtx, {
                    type: 'doughnut',
                    data: {
                        labels: data.top_countries.map(c => c.country),
                        datasets: [{
                            data: data.top_countries.map(c => c.clicks),
                            backgroundColor: ['#667eea', '#764ba2', '#f56565', '#48bb78', '#ed8936']
                        }]
                    }
                });
                
                // Device chart
                const deviceCtx = document.getElementById('deviceChart').getContext('2d');
                new Chart(deviceCtx, {
                    type: 'bar',
                    data: {
                        labels: ['Mobile', 'Desktop', 'Tablet', 'Bot'],
                        datasets: [{
                            label: 'Clicks',
                            data: [data.mobile_clicks || 0, data.desktop_clicks || 0, 
                                   data.tablet_clicks || 0, data.bot_clicks || 0],
                            backgroundColor: '#667eea'
                        }]
                    }
                });
            }
            
            // Create tracking link
            async function createTrackingLink() {
                const url = document.getElementById('originalUrl').value;
                const campaign = document.getElementById('campaignName').value || 'General';
                
                const response = await fetch('/api/create', {
                    method: 'POST',
                    headers: {'Content-Type': 'application/json'},
                    body: JSON.stringify({url: url, campaign: campaign})
                });
                
                const result = await response.json();
                
                if(result.success) {
                    const fullUrl = window.location.origin + '/t/' + result.track_code;
                    document.getElementById('trackingLink').textContent = fullUrl;
                    document.getElementById('linkResult').classList.remove('hidden');
                }
            }
            
            function copyToClipboard() {
                const link = document.getElementById('trackingLink').textContent;
                navigator.clipboard.writeText(link);
                alert('Link copied to clipboard!');
            }
            
            function testLink() {
                const link = document.getElementById('trackingLink').textContent;
                window.open(link, '_blank');
            }
            
            function refreshStats() {
                updateLiveStats();
            }
            
            // Initialize
            document.addEventListener('DOMContentLoaded', function() {
                updateLiveStats();
                // Refresh every 10 seconds
                setInterval(updateLiveStats, 10000);
            });
        </script>
    </body>
    </html>
    '''

@app.route('/')
def index():
    return get_homepage()

# ========== TRACKING ENGINE ==========
@app.route('/t/<track_code>')
def track_click(track_code):
    """Main tracking endpoint - collects visitor data and redirects"""
    c = DB.cursor()
    
    # Get original URL
    c.execute("SELECT original_url FROM links WHERE track_code = ? AND is_active = 1", (track_code,))
    result = c.fetchone()
    
    if not result:
        return "Tracking link not found", 404
    
    original_url = result[0]
    
    # Collect visitor data
    visitor_data = collect_visitor_data(request, track_code)
    
    # Save click data
    c.execute('''INSERT INTO clicks (
        track_code, ip_address, country, city, region, timezone,
        browser, browser_version, os, os_version, device_type,
        device_brand, is_mobile, is_tablet, is_bot, language,
        referrer, referrer_domain, utm_source, utm_medium, utm_campaign
    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)''',
    (
        track_code,
        visitor_data.get('ip'),
        visitor_data.get('country'),
        visitor_data.get('city'),
        visitor_data.get('region'),
        visitor_data.get('timezone'),
        visitor_data.get('browser'),
        visitor_data.get('browser_version'),
        visitor_data.get('os'),
        visitor_data.get('os_version'),
        visitor_data.get('device_type'),
        visitor_data.get('device_brand'),
        visitor_data.get('is_mobile'),
        visitor_data.get('is_tablet'),
        visitor_data.get('is_bot'),
        visitor_data.get('language'),
        visitor_data.get('referrer'),
        visitor_data.get('referrer_domain'),
        request.args.get('utm_source'),
        request.args.get('utm_medium'),
        request.args.get('utm_campaign')
    ))
    
    DB.commit()
    
    # Redirect to original URL
    return redirect(original_url)

def collect_visitor_data(request, track_code):
    """Collect comprehensive visitor information"""
    ip_address = request.remote_addr
    user_agent = request.headers.get('User-Agent', '')
    referrer = request.referrer
    
    # Parse user agent
    ua = parse(user_agent)
    
    # Get location data (using ip-api.com free tier)
    location_data = get_location_from_ip(ip_address)
    
    return {
        'ip': ip_address,
        'country': location_data.get('country'),
        'city': location_data.get('city'),
        'region': location_data.get('region'),
        'timezone': location_data.get('timezone'),
        'browser': ua.browser.family,
        'browser_version': ua.browser.version_string,
        'os': ua.os.family,
        'os_version': ua.os.version_string,
        'device_type': 'Mobile' if ua.is_mobile else 'Tablet' if ua.is_tablet else 'Desktop',
        'device_brand': ua.device.brand,
        'is_mobile': ua.is_mobile,
        'is_tablet': ua.is_tablet,
        'is_bot': ua.is_bot,
        'screen_size': request.headers.get('Sec-CH-UA-Mobile', ''),
        'language': request.headers.get('Accept-Language', '').split(',')[0],
        'referrer': referrer,
        'referrer_domain': referrer.split('/')[2] if referrer and '/' in referrer else 'Direct',
        'track_code': track_code
    }

def get_location_from_ip(ip):
    """Get geographical data from IP address"""
    try:
        # Using ip-api.com (free, 45 requests per minute)
        response = requests.get(f'http://ip-api.com/json/{ip}?fields=status,country,city,region,timezone', timeout=3)
        if response.status_code == 200:
            data = response.json()
            if data.get('status') == 'success':
                return data
    except:
        pass
    
    return {}

# ========== API ENDPOINTS ==========
@app.route('/api/create', methods=['POST'])
def api_create_link():
    """API endpoint to create new tracking links"""
    data = request.json
    original_url = data.get('url')
    campaign = data.get('campaign', 'General')
    
    if not original_url:
        return jsonify({'success': False, 'error': 'URL is required'})
    
    # Generate unique tracking code
    track_code = secrets.token_urlsafe(8).upper().replace('_', '').replace('-', '')[:10]
    
    c = DB.cursor()
    c.execute("INSERT INTO links (original_url, track_code, campaign_name) VALUES (?, ?, ?)",
              (original_url, track_code, campaign))
    DB.commit()
    
    return jsonify({
        'success': True,
        'track_code': track_code,
        'tracking_url': f"{request.host_url}t/{track_code}",
        'dashboard_url': f"{request.host_url}api/stats/{track_code}"
    })

@app.route('/api/stats/<track_code>')
def api_get_stats(track_code):
    """Get detailed statistics for a tracking code"""
    c = DB.cursor()
    
    # Basic stats
    c.execute("SELECT COUNT(*) FROM clicks WHERE track_code = ?", (track_code,))
    total_clicks = c.fetchone()[0]
    
    c.execute("SELECT COUNT(DISTINCT ip_address) FROM clicks WHERE track_code = ?", (track_code,))
    unique_visitors = c.fetchone()[0]
    
    c.execute("SELECT COUNT(DISTINCT country) FROM clicks WHERE track_code = ? AND country IS NOT NULL", (track_code,))
    unique_countries = c.fetchone()[0]
    
    # Top countries
    c.execute('''SELECT country, COUNT(*) as clicks 
                FROM clicks WHERE track_code = ? AND country IS NOT NULL 
                GROUP BY country ORDER BY clicks DESC LIMIT 5''', (track_code,))
    top_countries = [{'country': row[0], 'clicks': row[1]} for row in c.fetchall()]
    
    # Device breakdown
    c.execute("SELECT COUNT(*) FROM clicks WHERE track_code = ? AND is_mobile = 1", (track_code,))
    mobile_clicks = c.fetchone()[0]
    
    c.execute("SELECT COUNT(*) FROM clicks WHERE track_code = ? AND is_mobile = 0 AND is_tablet = 0", (track_code,))
    desktop_clicks = c.fetchone()[0]
    
    c.execute("SELECT COUNT(*) FROM clicks WHERE track_code = ? AND is_bot = 1", (track_code,))
    bot_clicks = c.fetchone()[0]
    
    # Recent clicks
    c.execute('''SELECT country, browser, device_type, click_time 
                FROM clicks WHERE track_code = ? 
                ORDER BY click_time DESC LIMIT 10''', (track_code,))
    
    recent_clicks = []
    for row in c.fetchall():
        recent_clicks.append({
            'country': row[0],
            'browser': row[1],
            'device': row[2],
            'time': row[3]
        })
    
    return jsonify({
        'track_code': track_code,
        'total_clicks': total_clicks,
        'unique_visitors': unique_visitors,
        'unique_countries': unique_countries,
        'top_countries': top_countries,
        'mobile_clicks': mobile_clicks,
        'desktop_clicks': desktop_clicks,
        'tablet_clicks': total_clicks - mobile_clicks - desktop_clicks,
        'bot_clicks': bot_clicks,
        'recent_clicks': recent_clicks
    })

@app.route('/api/overview')
def api_overview():
    """Get overview statistics for demo dashboard"""
    c = DB.cursor()
    
    c.execute("SELECT COUNT(*) FROM clicks")
    total_clicks = c.fetchone()[0]
    
    c.execute("SELECT COUNT(DISTINCT country) FROM clicks WHERE country IS NOT NULL")
    unique_countries = c.fetchone()[0]
    
    # Recent clicks for live feed
    c.execute('''SELECT country, browser, device_type, click_time 
                FROM clicks ORDER BY click_time DESC LIMIT 5''')
    
    recent_clicks = []
    for row in c.fetchall():
        recent_clicks.append({
            'country': row[0],
            'browser': row[1],
            'device': row[2],
            'time': row[3]
        })
    
    # Top countries for chart
    c.execute('''SELECT country, COUNT(*) as clicks 
                FROM clicks WHERE country IS NOT NULL 
                GROUP BY country ORDER BY clicks DESC LIMIT 5''')
    top_countries = [{'country': row[0], 'clicks': row[1]} for row in c.fetchall()]
    
    return jsonify({
        'total_clicks': total_clicks,
        'unique_countries': unique_countries,
        'recent_clicks': recent_clicks,
        'top_countries': top_countries
    })

# ========== EXPORT DATA ==========
@app.route('/api/export/<track_code>')
def export_data(track_code):
    """Export click data as CSV"""
    c = DB.cursor()
    c.execute('''SELECT click_time, country, city, browser, os, device_type, referrer 
                FROM clicks WHERE track_code = ? ORDER BY click_time DESC''', (track_code,))
    
    # Create CSV
    csv_data = "Timestamp,Country,City,Browser,OS,Device,Referrer\n"
    for row in c.fetchall():
        csv_data += f'{row[0]},{row[1] or ""},{row[2] or ""},{row[3]},{row[4]},{row[5]},{row[6] or ""}\n'
    
    return Response(
        csv_data,
        mimetype="text/csv",
        headers={"Content-Disposition": f"attachment;filename=clicks_{track_code}.csv"}
    )

# ========== WEBHOOK SIMULATION ==========
@app.route('/api/webhook/test', methods=['POST'])
def webhook_test():
    """Simulate webhook notifications for clicks"""
    data = request.json
    # In production, this would send to Slack, Discord, email, etc.
    print(f"📢 Webhook Notification: {data}")
    return jsonify({'success': True, 'message': 'Webhook received'})

# ========== MAIN ==========
if __name__ == '__main__':
    # For local development
    app.run(debug=True)
else:
    # For Vercel serverless environment
    pass