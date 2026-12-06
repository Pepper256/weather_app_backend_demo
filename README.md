# weather_app_backend_demo
What We’re Looking For: 

This section will focus on persistence with CRUD functionality as well as API calls and error handling. The more functionalities are in your code the greater the credibility of your submission. 

Make a weather app that: 
Let users enter a location (any of the following:  Zip Code/Postal Code, GPS Coordinates, Landmarks, Town, City, etc..)  and get the current weather.  You have autonomy to determine how to handle how the user should enter their location 
Shows the weather clearly, with any details you think are useful. 
Show database skills based on the 2.1 CRUD requirements (below)
Show an example of exporting data to any format as described in 2.3 Export Data (below)

To Stand Apart:  
Perform additional API integration as described in section 2.2 API Integration (below).  


2.1 CRUD - Please choose a database (SQL or noSQL) to have data persistence and incorporate the following functionality. 

CREATE - Allow user(s) to enter both a location and a date range and output temperate for that location within that date ranges specified. Store all this information into a database. 
Validate the date ranges
Validate that the location really exists (or allow fuzzy match for system to determine location)

READ - Allow users to also be able to read any of the weather information (and anything else stored in the database) they have requested previously (or even what others have entered). - Row level security is not necessary to segment the data by users.

UPDATE - Allow users to be able to update any of the weather information stored in the database. (You can pick which data should and shouldn't be updated).  
As above have validations so user input is not incoherent or a location is incorrect.

DELETE - Allow users to be able to delete any of the records in the database.


2.2 API Integration - Based on the information users provided (above) perform any of the following: 
Provide Youtube videos of the location user chose
Provide Google Map data of the location. (If location is not specific it is ok to show an approximate point of interest)
Be creative by using any additional API’s. 
Here are some free API's for reference = https://www.freecodecamp.org/news/public-apis-for-developers/


2.3 Data Export - Allow users to export data from the database into JSON, XML, CSV (delimited), PDF, Markdown output format(s).  - Feel free to pick whichever (or all) format(s) you prefer for the export. 

What We Need From You (for both Tech Assessment #1 & #2)


When: Please send us your project AS SOON AS POSSIBLE by submitting this Google form  no later than 7 days after receiving the assessment. If for special scenarios, you need more time to complete it, let us know. (If Dual Role applicant, then have 10 days to complete)

How: Share a link to your GitHub repo with the code and a brief README on how to run it and what you did. 
IMPORTANT: Public vs. Private repository options
Set your Github repository “public” and “open-source”. Or our tech team can’t access and evaluate your code. You can make the repository “private” after we finish code evaluation. 
Alternatively, you can set your repository to  private and then must allow collaboration from Github account = community@pmaccelerator.io & hr@pmaccelerator.io
Allow the ability to Clone or Download
Have a requirements file show which libraries/packages need to be installed


Share a short demo video explanation of your project. Provide a recorded screen sharing and also 1-2min demo showing & explaining both the code and output results based on above requirements. Share a viewable URL of the demo video in your submission.  (can be hosted on Google drive or YT, or Vimeo, etc..)
 
The weather app should include your name and an informational details which provides a description of the PM Accelerator (our LinkedIn page: Product Manager Accelerator has our company’s description).

## User story

As a user, I want to see the weather of the given location, so I can decide whether I can go out.

As a user, I want to view weather forcasts, so I can plan early.

As a user, I want to export what I've searched, so I can made detailed plans.

## Database Design

Models:

1. locations
location_id (primary key)
address
latitude
longitude
timezone
postal_code
create_time
update_time


2. daily_weathers
daily_weather_id (primary key)
location_id (foreign key)
date
highest_temperature
lowest_temperature
create_time
update_time

3. weathers
weather_id (primary key)
daily_weather_id (foreign key)
name
temperature
date_time
create_time
update_time

1 location to multiple daily_weathers
1 daily_weather to multiple weathers

all temperature stored is celsius

## Code Structure

main.py: entry point of system
docs/: documents
api/: apis
core/: core settings
models/: database models
schema/: data transfer schema
services/: service implementation
repo/: connect with database
utils/: utility code
tests/: code for testing


## Endpoints

locations:

GET /api/v1/locations?query=...   search for a location given address
GET /api/v1/locations/{location_id}    get 1 location

daily weathers:

GET /api/v1/daily-weathers
    ?location_id=...
    &start_date=...
    &end_date=...
    &limit=100
    &offset=0
GET /api/v1/daily-weathers/{daily_weather_id}
POST /api/v1/daily-weathers     query and create for given location and date 
body:
{
    "location": "Shanghai",
    "start_date": "2025-05-13",
    "end_date": "2025-05-15"
}

PATCH /api/v1/daily-weathers/{daily_weather_id}       update a daily weather record
DELETE /api/v1/daily-weathers/{daily_weather_id}      delete a daily weather record
GET /api/v1/daily-weathers/current?location=...&current_time=...    fetch current weather at the same hour as current_time
GET /api/v1/daily-weathers/today?location=...&current_time=...    fetch today's weather, the same date as current_time

export:

GET /api/v1/exports/daily-weathers?format=...&location_id=...&start_date=...&end_date=...

# Status code

200 ok
201 created
204 no content
400 bad request
404 not found
422 unprocessable entity
500 internal server error
502 bad gateway
503 service unavaliable
504 gateway timeout