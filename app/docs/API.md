# API endpoint definition

## Endpoints

1. locations:

GET /api/v1/locations?query=...   
search for a location given address
parameters:

query: location address

GET /api/v1/locations/{location_id}    
get 1 location

2. daily weathers:

GET /api/v1/daily-weathers
    ?location_id=...
    &start_date=...
    &end_date=...
    &limit=100
    &offset=0
get daily weathers given information

parameters:

location_id: id of location

start_date: starting date of weather

end_date: ending date of weather

limit: maximum number of records returned

offset: number of records to skip

GET /api/v1/daily-weathers/{daily_weather_id}
get 1 daily weather

POST /api/v1/daily-weathers     
query and create for given location and date 
body:
{
    "location": "Shanghai",
    "start_date": "2025-05-13",
    "end_date": "2025-05-15"
}

PATCH /api/v1/daily-weathers/{daily_weather_id}       
update a daily weather record. Only highest_temperature and lowest_temperature can be modified.

body:
{
    "highest_temperature": 25.0,
    "lowest_temperature": 15.0
}

DELETE /api/v1/daily-weathers/{daily_weather_id}      
delete a daily weather record

GET /api/v1/daily-weathers/current?location=...&current_time=...    
fetch current weather at the same hour as current_time

parameters:

location: location address

current_time: timezone-aware ISO 8601 timestamp, e.g. 2026-12-06T14:00:00+08:00

GET /api/v1/daily-weathers/today?location=...&current_time=...    
fetch today's weather, the same date as current_time

parameters:

location: location address

current_time: client current time

3. weathers:

GET /api/v1/weathers/{weather_id}
get the weather data given weather id

PATCH /api/v1/weathers/{weather_id}
update the weather data given weather id

body:
{
    "name": "Light rain",
    "temperature": 18.5
}

parameters:

name: name of weather, Clear Sky, for example, optional

temperature: temperature of weather in celcius, optional

At least one of name or temperature is required.
date_time and daily_weather_id cannot be updated.
Updating temperature recalculates the parent daily high/low.

DELETE /api/v1/weathers/{weather_id}
delete weather data given id

Deleting an hourly record recalculates the parent daily high/low
when other hourly records remain.

4. export:

GET /api/v1/exports/daily-weathers?format=...&location_id=...&start_date=...&end_date=...
export the data in given format, given location, start_date and end_date

parameters:

format: format of export, value must be json, csv, markdown, xml or pdf

location_id: id of location

start_date: starting date of weather

end_date: ending date of weather

5. other:

GET /api/v1/youtube/videos?query=...&location=...&max_videos=...   
return the youtube videos based on given location

parameter:

query: keyword for searching on YouTube

location: location restriction of searching

max_videos: maximum number of video retrieved

## Status code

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