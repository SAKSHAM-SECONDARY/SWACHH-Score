from flask import Flask, render_template, request
from datetime import datetime

app = Flask(__name__)

# Store ratings in memory (in real app, use database)
ratings_data = []

# Location categories
LOCATION_TYPES = {
    "railway_station": {
        "name": "Railway Station",
        "icon": "🚂",
        "tips": [
            "Report overflowing dustbins to station master",
            "Use RailMadad app for complaints",
            "Appreciate clean stations on social media"
        ]
    },
    "bus_stand": {
        "name": "Bus Stand",
        "icon": "🚌",
        "tips": [
            "Contact local transport authority",
            "Use Swachh Bharat app to report",
            "Organize community clean-up drives"
        ]
    },
    "park": {
        "name": "Public Park/Garden",
        "icon": "🌳",
        "tips": [
            "Inform Municipal Corporation",
            "Join local RWA for cleanliness drives",
            "Don't litter - use dustbins provided"
        ]
    },
    "market": {
        "name": "Market/Shopping Area",
        "icon": "🏪",
        "tips": [
            "Report to Market Committee",
            "Support shops with good waste management",
            "Carry reusable bags"
        ]
    },
    "hospital": {
        "name": "Hospital/Health Center",
        "icon": "🏥",
        "tips": [
            "Report to Hospital Administration",
            "Hygiene is critical in healthcare",
            "Contact Health Department if needed"
        ]
    },
    "school": {
        "name": "School/College",
        "icon": "🏫",
        "tips": [
            "Inform Principal or Management",
            "Start student cleanliness clubs",
            "Educate peers about Swachh Bharat"
        ]
    },
    "temple": {
        "name": "Temple/Religious Place",
        "icon": "🛕",
        "tips": [
            "Speak with temple committee",
            "Volunteer for cleanliness",
            "Cleanliness is next to godliness"
        ]
    },
    "other": {
        "name": "Other Public Place",
        "icon": "📍",
        "tips": [
            "Contact local Municipal Corporation",
            "Use Swachh Bharat Mission helpline",
            "Report via MyGov app"
        ]
    }
}

def get_cleanliness_status(rating):
    if rating >= 4:
        return {
            "status": "Excellent",
            "color": "green",
            "emoji": "✨",
            "message": "This place is maintaining high cleanliness standards! Keep it up!"
        }
    elif rating >= 3:
        return {
            "status": "Good",
            "color": "lightgreen",
            "emoji": "👍",
            "message": "Cleanliness is decent but can be improved further."
        }
    elif rating >= 2:
        return {
            "status": "Needs Improvement",
            "color": "orange",
            "emoji": "⚠️",
            "message": "Attention needed! Report to authorities for better maintenance."
        }
    else:
        return {
            "status": "Poor",
            "color": "red",
            "emoji": "🚨",
            "message": "Urgent action required! Please report to authorities immediately."
        }


@app.route("/", methods=["GET", "POST"])
def index():
    if request.method == "POST":
        name = request.form.get("name", "").strip()
        location = request.form.get("location", "").strip()
        location_type = request.form.get("location_type")
        rating = int(request.form.get("rating"))
        issue = request.form.get("issue", "").strip()
        
        # Store the rating
        rating_entry = {
            "name": name or "Anonymous",
            "location": location,
            "location_type": location_type,
            "rating": rating,
            "issue": issue,
            "timestamp": datetime.now().strftime("%d-%m-%Y %H:%M")
        }
        ratings_data.append(rating_entry)
        
        # Get location info and cleanliness status
        location_info = LOCATION_TYPES.get(location_type, LOCATION_TYPES["other"])
        status_info = get_cleanliness_status(rating)
        
        # Calculate statistics
        total_ratings = len(ratings_data)
        avg_rating = sum(r["rating"] for r in ratings_data) / total_ratings if total_ratings > 0 else 0
        
        return render_template(
            "result.html",
            name=rating_entry["name"],
            location=location,
            location_info=location_info,
            rating=rating,
            issue=issue,
            status_info=status_info,
            total_ratings=total_ratings,
            avg_rating=round(avg_rating, 1),
            timestamp=rating_entry["timestamp"]
        )
    
    return render_template("index.html", location_types=LOCATION_TYPES)


@app.route("/leaderboard")
def leaderboard():
    # Get recent ratings
    recent_ratings = sorted(ratings_data, key=lambda x: x["timestamp"], reverse=True)[:10]
    
    # Calculate location-wise average
    location_stats = {}
    for rating in ratings_data:
        loc_type = rating["location_type"]
        if loc_type not in location_stats:
            location_stats[loc_type] = {"total": 0, "count": 0}
        location_stats[loc_type]["total"] += rating["rating"]
        location_stats[loc_type]["count"] += 1
    
    # Sort by average rating
    sorted_locations = []
    for loc_type, stats in location_stats.items():
        avg = stats["total"] / stats["count"]
        sorted_locations.append({
            "type": loc_type,
            "name": LOCATION_TYPES[loc_type]["name"],
            "icon": LOCATION_TYPES[loc_type]["icon"],
            "avg_rating": round(avg, 1),
            "count": stats["count"]
        })
    sorted_locations.sort(key=lambda x: x["avg_rating"], reverse=True)
    
    total_ratings = len(ratings_data)
    overall_avg = sum(r["rating"] for r in ratings_data) / total_ratings if total_ratings > 0 else 0
    
    return render_template(
        "leaderboard.html",
        recent_ratings=recent_ratings,
        sorted_locations=sorted_locations,
        location_types=LOCATION_TYPES,
        total_ratings=total_ratings,
        overall_avg=round(overall_avg, 1)
    )


if __name__ == "__main__":
    app.run(debug=True)