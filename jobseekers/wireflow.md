```mermaid
flowchart TD
  home["/  Landing"]
  signup["/accounts/signup"]
  login["/accounts/login"]
  choose["/accounts/choose_signup<br/>Looking for a job? or Hiring?"]
  js["/jobseekers/<br/>Dashboard"]
  rec["/recruiters/<br/>Dashboard"]
  logout["/accounts/logout"]

  home -->|not signed in| signup
  home -->|not signed in| login
  home -->|signed in| js
  home -->|signed in| rec
  home -->|signed in| logout
  logout --> home

  signup -->|creates account and logs in| roleCheck
  login -->|authenticates| roleCheck
  roleCheck{"Has a role?"}
  roleCheck -->|none| choose
  roleCheck -->|job seeker only| js
  roleCheck -->|recruiter only| rec
  roleCheck -->|both| home
  choose -->|Looking for a Job?| js
  choose -->|Hiring?| rec

  js --> edit["/jobseekers/profile/edit/"]
  js --> profile["/jobseekers/profile/username/"]
  js --> map["/jobseekers/profile/map-filter/"]
  js --> chat["/chat/username/<br/>Direct messages"]
  js --> apps["Stay on dashboard<br/>add / status / archive / restore"]

  edit -->|Save| profile
  edit -->|Cancel| profile
  edit -->|Back| js
  profile -->|Back| js
  profile -->|owner| edit
  map -->|Add Opportunity| opp["/opportunities/"]
  map -->|Back| js
  chat -->|send message| chat

  rec --> jobs["/recruiters/jobs/"]
  rec --> msg["/recruiters/message"]
  rec --> chat
  rec --> profiles["/jobseekers/profiles"]
  rec -->|staff only| mod["/recruiters/jobs/moderation/"]

  jobs --> newJob["/recruiters/jobs/new/"]
  jobs --> editJob["/recruiters/jobs/id/edit/"]
  newJob --> jobs
  editJob --> jobs
  mod -->|approve / remove| mod
  profiles --> profile
  profile -->|recruiter| email["/recruiters/email"]
```
