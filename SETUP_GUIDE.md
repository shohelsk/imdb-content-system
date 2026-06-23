# Setting Up the IMDb Content System

Here's how to get this running on your machine. Should take about 5 minutes if everything goes smoothly.

## Before You Start

Make sure you've got these installed:
- Python 3.8 or newer (`python3 --version` to check)
- MongoDB, up and running
- pip (`pip --version`)

## Getting It Running

### 1. Go to the project folder

```bash
cd /Users/srikantht/EIS/Projects/OP/imdb-content-system
```

### 2. Set up a virtual environment

```bash
python3 -m venv venv
source venv/bin/activate
```

### 3. Install the dependencies

```bash
pip install -r requirements.txt
```

### 4. Set up your environment file

```bash
cp .env.example .env
mkdir uploads
```

### 5. Start MongoDB

If you installed it through Homebrew:

```bash
brew services start mongodb-community
```

Or if you'd rather start it manually:

```bash
mongod --dbpath /usr/local/var/mongodb
```

### 6. Fire up the app

```bash
python run.py
```

It'll be live at `http://localhost:5000`.

## Make Sure It Actually Works

Hit the health endpoint:

```bash
curl http://localhost:5000/api/health
```

You should see something like:

```json
{
  "status": "healthy",
  "service": "IMDb Content System"
}
```

## Try It Out With Some Sample Data

### Make a quick test CSV

```bash
cat > test_movies.csv << 'EOF'
budget,homepage,original_language,original_title,overview,release_date,revenue,runtime,status,title,vote_average,vote_count,production_company_id,genre_id,languages
30000000.0,http://toystory.disney.com/toy-story,en,Toy Story,Led by Woody...,1995-10-30,373554033.0,81,Released,Toy Story,7.7,5415.0,3,16,['English']
65000000.0,,en,Jumanji,When siblings Judy...,1995-12-15,262797249.0,104,Released,Jumanji,6.9,2413.0,559,12,['English']
EOF
```

### Upload it

```bash
curl -X POST http://localhost:5000/api/upload \
  -F "file=@test_movies.csv"
```

### Pull the data back out

```bash
curl "http://localhost:5000/api/movies?page=1&page_size=10"
```

## Prefer Docker?

That works too:

```bash
# Spin everything up
docker-compose up -d

# Tail the logs
docker-compose logs -f api

# Shut it down
docker-compose down
```

## When Things Go Wrong

**MongoDB won't start**

```bash
# Is it even running?
ps aux | grep mongod

# Check what it's complaining about
tail -f /usr/local/var/log/mongodb/mongo.log
```

**Port 5000 is already taken**

```bash
# Find out what's using it
lsof -i :5000

# And kill it
kill -9 <PID>
```

**Getting import errors**

```bash
# Did you forget to activate the venv?
source venv/bin/activate

# Or just nuke and reinstall everything
pip install -r requirements.txt --force-reinstall
```

## What's Next

1. Grab the Postman collection (`postman_collection.json`) and import it
2. Download the sample CSV from the Google Drive link you were given
3. Upload it through `/api/upload`
4. Poke around the data — try the filters and sorting options

## API Endpoints, At a Glance

- `GET /api/health` — make sure it's alive
- `POST /api/upload` — upload a CSV
- `GET /api/movies` — pull movies, with pagination/filters/sorting
- `GET /api/stats` — database stats

Full API docs live in `README.md`.

## Still Stuck?

A few things to check:
1. Look at the application logs
2. Double-check MongoDB is actually running
3. Confirm dependencies installed cleanly
4. Make sure your `.env` file is set up right