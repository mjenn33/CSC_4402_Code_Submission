RUNNING THE CODE:
    - Make sure to have python3, flask, and sqlite3 installed
    - You can install Flask using the command while in the project folder:
        pip install flask
    - You will also need a command-line environment to run commands (such as cygwin terminal)

    First you must enter a virtual environment using a terminal with the command:
        source virt/Scripts/activate
    Then you can run the project with the command:
        flask run
    Note: If this fails, try running this command first and then run the previous command
        export FLASK_APP=app.py

RUNNING THE TEST SCRIPTS:
    You can either:
        - Double click/open the file testscripts.exe
        - This will open a terminal with the output of the 5 test scripts
        - You can then press Enter to close the terminal
    Or:
        - Go back to your terminal and run the command:
            python3 testscripts.py 
        - This will output the test scripts' outputs into the terminal

DATABASE:
    You can access the database from the file store.db
