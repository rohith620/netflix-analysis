import os
import random
import pandas as pd

# Create output folder
os.makedirs("data", exist_ok=True)

random.seed(42)

types = ["Movie", "TV Show"]
categories = {
    "Movie": [
        "Dramas", "Comedies", "Action & Adventure", "Documentaries", "Thrillers",
        "Sci-Fi & Fantasy", "Horror Movies", "Children & Family Movies", "Romantic Movies",
        "Anime Features", "Independent Movies", "Classic Movies"
    ],
    "TV Show": [
        "International TV Shows", "TV Dramas", "TV Comedies", "Crime TV Shows",
        "Docuseries", "Anime Series", "Reality TV", "TV Action & Adventure",
        "TV Sci-Fi & Fantasy", "British TV Shows", "Kids' TV"
    ]
}

directors = [
    "Christopher Nolan", "Martin Scorsese", "Quentin Tarantino", "Steven Spielberg",
    "Denis Villeneuve", "Guillermo del Toro", "David Fincher", "Greta Gerwig",
    "Bong Joon-ho", "Ava DuVernay", "Spike Lee", "S.S. Rajamouli",
    "Karan Johar", "Anurag Kashyap", "Hayao Miyazaki", "Ridley Scott",
    "Alfonso Cuarón", "Taika Waititi", "Jordan Peele", "Unknown Director"
]

actors = [
    "Leonardo DiCaprio", "Robert De Niro", "Meryl Streep", "Shah Rukh Khan",
    "Viola Davis", "Denzel Washington", "Scarlett Johansson", "Cillian Murphy",
    "Margot Robbie", "Pedro Pascal", "Deepika Padukone", "Song Kang-ho",
    "Ryan Gosling", "Emma Stone", "Brad Pitt", "Christian Bale",
    "Florence Pugh", "Keanu Reeves", "Zendaya", "Tom Hardy",
    "Mahershala Ali", "Idris Elba", "Cate Blanchett", "Dev Patel"
]

countries = [
    "United States", "India", "United Kingdom", "South Korea", "Japan",
    "Spain", "France", "Canada", "Germany", "Mexico", "Australia",
    "Brazil", "Italy", "Nigeria", "Colombia"
]

ratings = ["PG-13", "TV-MA", "R", "PG", "TV-14", "TV-PG", "G", "TV-Y7", "NC-17"]

title_prefixes = [
    "The Dark", "Shadow of", "Beyond", "Chronicles of", "The Golden", "Lost in",
    "Code", "Cyber", "Midnight", "The Last", "Kingdom of", "Secret", "Rising",
    "Echoes of", "Project", "Legend of", "Operation", "City of", "Heart of", "The Red"
]

title_nouns = [
    "Horizon", "Empire", "Legacy", "Matrix", "Rebellion", "Whisper", "Storm",
    "Protocol", "Labyrinth", "Ascent", "Desire", "Paragon", "Frontier", "Dynasty",
    "Vortex", "Symphony", "Paradox", "Mirage", "Odyssey", "Genesis"
]

plot_templates = [
    "When a cryptic secret surfaces in {country}, a determined specialist must unravel a web of deceit before time runs out.",
    "A heartwarming tale set in {country} following a group of eccentric friends navigating love, ambition, and unexpected twists.",
    "After an unexpected event, a brave protagonist embarks on a high-stakes journey across {country} to reclaim their legacy.",
    "An eye-opening investigation uncovering hidden truths and structural mysteries behind historic events in {country}.",
    "In a futuristic city, an elite officer partners with an unexpected ally to halt a rogue AI threat before total collapse.",
    "A gripping psychological thriller where memory, reality, and deception blur into a dangerous game of survival.",
    "An epic saga exploring power, loyalty, and betrayal among rival factions competing for ultimate supremacy.",
    "A young prodigy discovers extraordinary abilities and must defend their homeland against an encroaching dark force.",
    "A riveting documentary shedding light on untold human stories, cultural transformations, and resilient communities.",
    "A suspenseful heist adventure where a team of masterminds executes the most daring heist in modern history."
]

records = []
start_id = 80000000

for i in range(1, 1250):
    t_type = random.choices(types, weights=[0.68, 0.32])[0]
    
    prefix = random.choice(title_prefixes)
    noun = random.choice(title_nouns)
    num = f" {random.randint(1, 99)}" if random.random() < 0.15 else ""
    title = f"{prefix} {noun}{num}"
    
    dir_name = random.choice(directors) if (t_type == "Movie" or random.random() > 0.4) else "Unknown Director"
    
    sample_cast = random.sample(actors, random.randint(2, 4))
    cast_str = ", ".join(sample_cast)
    
    country_sample = random.sample(countries, random.randint(1, 2))
    country_str = ", ".join(country_sample)
    
    date_added_year = random.randint(2015, 2024)
    months = ["January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November", "December"]
    date_added_month = random.choice(months)
    date_added_day = random.randint(1, 28)
    date_added = f"{date_added_month} {date_added_day}, {date_added_year}"
    
    release_year = date_added_year - random.randint(0, 8)
    if random.random() < 0.1:
        release_year = random.randint(1990, 2014)
        
    rating = random.choice(ratings)
    
    if t_type == "Movie":
        duration = f"{random.randint(75, 175)} min"
    else:
        seasons = random.randint(1, 6)
        duration = f"{seasons} Season" if seasons == 1 else f"{seasons} Seasons"
        
    sample_cats = random.sample(categories[t_type], random.randint(1, 3))
    listed_in = ", ".join(sample_cats)
    
    plot_template = random.choice(plot_templates)
    description = plot_template.format(country=country_sample[0])
    
    imdb_score = round(random.uniform(5.2, 9.2), 1)
    
    records.append({
        "show_id": f"s{i}",
        "type": t_type,
        "title": title,
        "director": dir_name,
        "cast": cast_str,
        "country": country_str,
        "date_added": date_added,
        "release_year": release_year,
        "rating": rating,
        "duration": duration,
        "listed_in": listed_in,
        "description": description,
        "imdb_score": imdb_score
    })

df = pd.DataFrame(records)
df.to_csv("data/netflix_titles.csv", index=False)
print(f"Generated dataset with {len(df)} Netflix titles at data/netflix_titles.csv")
