*** Settings ***
Library           Process
Library           RequestsLibrary
Suite Setup       Start Web App
Suite Teardown    Stop Web App

*** Variables ***
${BASE_URL}          http://127.0.0.1:5051
${PROJECT_ROOT}      ${CURDIR}/../..
${WEB_PROCESS}       ${NONE}
&{MODE_PVP}          pelimuoto=pvp
&{MODE_AI}           pelimuoto=ai
&{MODE_SMART_AI}     pelimuoto=smart_ai
&{MOVE_ROCK}         siirto=k
&{MOVE_SCISSORS}     siirto=s
&{MOVE_PAPER}        siirto=p

*** Test Cases ***
Homepage Shows Every Game Mode
    [Tags]    web
    ${response}=    GET On Session    kps    /
    Should Be Equal As Integers    ${response.status_code}    200
    Should Contain    ${response.text}    Pelaaja vastaan pelaaja
    Should Contain    ${response.text}    Perinteinen tekoäly
    Should Contain    ${response.text}    Parannettu tekoäly
    Should Contain    ${response.text}    kolmella voitolla ja kahden voiton johdolla
    ${stylesheet}=    GET On Session    kps    /static/style.css
    Should Be Equal As Integers    ${stylesheet.status_code}    200

Player Versus Player Hides First Move Until Both Choose
    [Tags]    web
    Start Match    ${MODE_PVP}
    Submit Move    ${MOVE_ROCK}
    ${response}=    GET On Session    kps    /peli
    Should Contain    ${response.text}    Pelaaja 2, sinun vuorosi
    Should Not Contain    ${response.text}    Viimeisin kierros

    Submit Move    ${MOVE_SCISSORS}
    ${response}=    GET On Session    kps    /peli
    Should Contain    ${response.text}    Pelaaja 1 voitti kierroksen
    Should Contain    ${response.text}    Pelaaja 1: Kivi
    Should Contain    ${response.text}    Pelaaja 2: Sakset

Classic AI Plays Against The Player
    [Tags]    web
    Start Match    ${MODE_AI}
    Submit Move    ${MOVE_ROCK}
    ${response}=    GET On Session    kps    /peli
    Should Contain    ${response.text}    Tekoäly voitti kierroksen
    Should Contain    ${response.text}    Tekoäly: Paperi

Improved AI Remembers Player Moves
    [Tags]    web
    Start Match    ${MODE_SMART_AI}
    Submit Move    ${MOVE_ROCK}
    ${response}=    GET On Session    kps    /peli
    Should Contain    ${response.text}    Tasapeli

    Submit Move    ${MOVE_PAPER}
    ${response}=    GET On Session    kps    /peli
    Should Contain    ${response.text}    Sinä voitit kierroksen
    Should Contain    ${response.text}    Tasapelit

Match Ends With Three Wins And A Two-Point Lead
    [Tags]    web
    Start Match    ${MODE_PVP}
    Player One Wins Round
    Player One Wins Round
    Player Two Wins Round
    Player One Wins Round
    ${response}=    GET On Session    kps    /peli
    Should Contain    ${response.text}    Pelaaja 1 voitti!
    Should Not Contain    ${response.text}    Valitse siirtosi

Match Continues With Three Wins And Only A One-Point Lead
    [Tags]    web
    Start Match    ${MODE_PVP}
    Player One Wins Round
    Player One Wins Round
    Player Two Wins Round
    Player Two Wins Round
    Player One Wins Round
    ${response}=    GET On Session    kps    /peli
    Should Not Contain    ${response.text}    Ottelun voittaja
    Should Contain    ${response.text}    Kierros 6

    Player One Wins Round
    ${response}=    GET On Session    kps    /peli
    Should Contain    ${response.text}    Pelaaja 1 voitti!

Second Player Can Win With Three Wins And A Two-Point Lead
    [Tags]    web
    Start Match    ${MODE_PVP}
    Player Two Wins Round
    Player Two Wins Round
    Player One Wins Round
    Player Two Wins Round
    ${response}=    GET On Session    kps    /peli
    Should Contain    ${response.text}    Pelaaja 2 voitti!

Player Can End Match Manually
    [Tags]    web
    Start Match    ${MODE_PVP}
    ${response}=    POST On Session    kps    /lopeta
    Should Be Equal As Integers    ${response.status_code}    200
    Should Contain    ${response.text}    Lopetit ottelun.

Player Can Replay The Same Game Mode
    [Tags]    web
    Start Match    ${MODE_PVP}
    FOR    ${round}    IN RANGE    3
        Player One Wins Round
    END
    ${finished}=    GET On Session    kps    /peli
    Should Contain    ${finished.text}    Pelaaja 1 voitti!
    Should Contain    ${finished.text}    Uusintaottelu
    Should Contain    ${finished.text}    name="pelimuoto" value="pvp"

    ${response}=    POST On Session    kps    /uusi    data=${MODE_PVP}
    Should Be Equal As Integers    ${response.status_code}    200
    ${restarted}=    GET On Session    kps    /peli
    Should Contain    ${restarted.text}    Pelaaja vastaan pelaaja
    Should Contain    ${restarted.text}    Kierros 1
    Should Not Contain    ${restarted.text}    Ottelun voittaja

*** Keywords ***
Start Web App
    ${process}=    Start Process    uv    run    src/web_app.py    cwd=${PROJECT_ROOT}    env:KPS_PORT=5051
    Set Suite Variable    \${WEB_PROCESS}    ${process}
    Create Session    kps    ${BASE_URL}    max_retries=0    timeout=2
    Wait Until Keyword Succeeds    15s    1s    Homepage Should Be Available
    ${running}=    Is Process Running    ${WEB_PROCESS}
    Should Be True    ${running}    Web application process did not stay running.

Stop Web App
    ${running}=    Is Process Running    ${WEB_PROCESS}
    IF    ${running}
        Terminate Process    ${WEB_PROCESS}
    END
    Delete All Sessions

Homepage Should Be Available
    ${response}=    GET On Session    kps    /
    Should Be Equal As Integers    ${response.status_code}    200

Start Match
    [Arguments]    ${mode}
    ${response}=    POST On Session    kps    /uusi    data=${mode}
    Should Be Equal As Integers    ${response.status_code}    200

Submit Move
    [Arguments]    ${move}
    ${response}=    POST On Session    kps    /siirto    data=${move}
    Should Be Equal As Integers    ${response.status_code}    200

Player One Wins Round
    Submit Move    ${MOVE_ROCK}
    Submit Move    ${MOVE_SCISSORS}

Player Two Wins Round
    Submit Move    ${MOVE_SCISSORS}
    Submit Move    ${MOVE_ROCK}
