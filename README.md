# Weather App Backend Demo

## Description

This project is coded for Product Manager Accelerator.

### About the company

The Product Manager Accelerator Program is designed to support PM professionals through every stage of their careers. From students looking for entry-level jobs to Directors looking to take on a leadership role, our program has helped over hundreds of students fulfill their career aspirations.

Our Product Manager Accelerator community are ambitious and committed. Through our program they have learnt, honed and developed new PM and leadership skills, giving them a strong foundation for their future endeavors.

Here are the examples of services we offer. Check out our website (link under my profile) to learn more about our services.

🚀 PMA Pro
End-to-end product manager job hunting program that helps you master FAANG-level Product Management skills, conduct unlimited mock interviews, and gain job referrals through our largest alumni network. 25% of our offers came from tier 1 companies and get paid as high as $800K/year. 

🚀 AI PM Bootcamp
Gain hands-on AI Product Management skills by building a real-life AI product with a team of AI Engineers, data scientists, and designers. We will also help you launch your product with real user engagement using our 100,000+ PM community and social media channels. 

🚀 PMA Power Skills
Designed for existing product managers to sharpen their product management skills, leadership skills, and executive presentation skills

🚀 PMA Leader
We help you accelerate your product management career, get promoted to Director and product executive levels, and win in the board room. 

🚀 1:1 Resume Review
We help you rewrite your killer product manager resume to stand out from the crowd, with an interview guarantee.Get started by using our FREE killer PM resume template used by over 14,000 product managers. https://www.drnancyli.com/pmresume

🚀 We also published over 500+ free training and courses. Please go to my YouTube channel https://www.youtube.com/c/drnancyli and Instagram @drnancyli to start learning for free today.

Website
https://www.pmaccelerator.io/

Phone
+19548891063Phone number is +19548891063

Industry
E-Learning Providers

Company size
2-10 employees

180 associated members LinkedIn members who’ve listed Product Manager Accelerator as their current workplace on their profile.

Headquarters
Boston, MA

Founded
2020

Specialties
Product Management, Product Manager, Product Management Training, Product Management Certification, Product Lead, Product Executive, Associate Product Manager, product management coaching, product manager resume, Product Management Interview, VP of Product, Director of Product, Chief Product Officer, and AI Product ManagementWW

## Running

1. copy .env.example and rename to .env

2. fill in the relevant fields

3. start the backend with the following command


```
uvicorn app.main:app --reload --port 8000
```

## User story

As a user, I want to see the weather of the given location, so I can decide whether I can go out.

As a user, I want to view weather forcasts, so I can plan early.

As a user, I want to export what I've searched, so I can made detailed plans.

## Database Design

Models:

1. locations\
location_id (primary key)\
address\
latitude\
longitude\
timezone\
postal_code\
create_time\
update_time


2. daily_weathers\
daily_weather_id (primary key)\
location_id (foreign key)\
date\
highest_temperature\
lowest_temperature\
create_time\
update_time

3. weathers\
weather_id (primary key)\
daily_weather_id (foreign key)\
name\
temperature\
date_time\
create_time\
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

### 1. locations:

GET /api/v1/locations?query=...\
search for a location given address

#### parameters:

query: location address

GET /api/v1/locations/{location_id}\
get 1 location

### 2. daily weathers:

GET /api/v1/daily-weathers\
    ?location_id=...\
    &start_date=...\
    &end_date=...\
    &limit=100\
    &offset=0\
get daily weathers given information

#### parameters:

location_id: id of location

start_date: starting date of weather

end_date: ending date of weather

limit: maximum number of records returned

offset: number of records to skip

GET /api/v1/daily-weathers/{daily_weather_id}\
get 1 daily weather

POST /api/v1/daily-weathers     \
query and create for given location and date \
body:\
{\
    "location": "Shanghai",\
    "start_date": "2025-05-13",\
    "end_date": "2025-05-15"\
}

PATCH /api/v1/daily-weathers/{daily_weather_id}\
update a daily weather record. Only highest_temperature and lowest_temperature can be modified.

body:\
{\
    "highest_temperature": 25.0,\
    "lowest_temperature": 15.0\
}

DELETE /api/v1/daily-weathers/{daily_weather_id}\
delete a daily weather record

GET /api/v1/daily-weathers/current?location=...&current_time=...\
fetch current weather at the same hour as current_time

#### parameters:

location: location address

current_time: timezone-aware ISO 8601 timestamp, e.g. 2026-12-06T14:00:00+08:00

GET /api/v1/daily-weathers/today?location=...&current_time=...\
fetch today's weather, the same date as current_time

#### parameters:

location: location address

current_time: client current time

### 3. weathers:

GET /api/v1/weathers/{weather_id}\
get the weather data given weather id

PATCH /api/v1/weathers/{weather_id}\
update the weather data given weather id

body:\
{\
    "name": "Light rain",\
    "temperature": 18.5\
}

#### parameters:

name: name of weather, for example: Clear Sky, optional

temperature: temperature of weather in celcius, optional

At least one of name or temperature is required.\
date_time and daily_weather_id cannot be updated.\

DELETE /api/v1/weathers/{weather_id}\
delete weather data given id

### 4. export:

GET /api/v1/exports/daily-weathers?format=...&location_id=...&start_date=...&end_date=...\
export the data in given format, given location, start_date and end_date

#### parameters:

format: format of export, value must be json, csv, markdown, xml or pdf

location_id: id of location

start_date: starting date of weather

end_date: ending date of weather

### 5. other:

GET /api/v1/youtube/videos?query=...&location=...&max_videos=...\
return the youtube videos based on given location

#### parameter:

query: keyword for searching on YouTube

location: location restriction of searching

max_videos: maximum number of video retrieved

## Status code

200 ok\
201 created\
204 no content\
400 bad request\
404 not found\
422 unprocessable entity\
500 internal server error\
502 bad gateway\
503 service unavaliable\
504 gateway timeout