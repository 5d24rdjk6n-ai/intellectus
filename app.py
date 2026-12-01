import uuid
import os
import dotenv
from pathlib import Path
from flask import Flask, render_template, request, session, url_for, redirect
from werkzeug.security import generate_password_hash

from database_manager import get_users_by_username, get_users_by_user_id, create_user, add_metadata, get_metadata
from user_authentication_checks import authenticate_user
from ai_manager import query_intent_classifier, query_module_leader, query_lecturer, query_module_identity_agent, query_file_naming_agent, query_reviewer
from obsidian_file_writer import save_to_obsidian
from metadata import metadata_generator
app = Flask(__name__)
#Load the secret key so session does complain
dotenv.load_dotenv()
app.secret_key = os.environ.get('SECRET_KEY')

@app.route('/', methods=['GET', 'POST'])
def index():
    if session.get('authenticated'):
        return redirect(url_for('home_page'))
    else:
        if request.method == 'POST':
            # Get the username and password entered by the user
            username = request.form.get('username')
            password = request.form.get('password')
            #Find that user in the mongodb database
            user = get_users_by_username(username) if username else None
            if user is not None:
                #Check if the password is correct
                check_user = authenticate_user(password, user.get("hashed_password"))
                #If the user password is correct create a cookie to say they are authenticated and add the user_id from the database to the session cookie
                if check_user is True:
                    session["authenticated"] = True
                    session["user_id"] = user["user_id"]
                    return redirect(url_for('home_page'))
                #If the user password is incorrect then tell them and return them to the index page
                else:
                    result = "Invalid username or password."
                    return render_template('index.html', result=result, title='Login')
            else:
                #if the user doesnt provide a username then tell them and return to the index page
                result = "Invalid username or password."
                return render_template('index.html', result=result, title='Login')

    return render_template('index.html', title='Login')

@app.route('/signup', methods=['GET', 'POST'])
def signup():
    #Get the data inputted by the user on the form
    username = request.form.get("username")
    password = request.form.get("password")
    confirm_password = request.form.get("confirm_password")

    #If the user doesnt give a username tell them and return them to the signup page
    if not username:
        return render_template('signup.html', result="Username cannot be empty.", title='Signup')
    else:
        #If the user doesnt give a password tell them and return them to the signup page
        if not password:
            return render_template('signup.html', result="Password cannot be empty.", title='Signup')
        else:
            #If the users passwords do not match then tell them and return them to the signup page
            if password != confirm_password:
                return render_template('signup.html', result="Passwords do not match.", title='Signup')
            else:
                #check if the user already exists
                if get_users_by_username(username):
                    return render_template('signup.html', result="Invalid username or password.", title='Signup')
                #If the user doesnt exist then create there account
                else:
                    #prepare the data for the database
                    hashed_password = generate_password_hash(password)
                    user = {"user_id": str(uuid.uuid4()), "username": username, "hashed_password": hashed_password}
                    created_user = create_user(user)
                    #Check that the user account was created
                    if not created_user:
                        return render_template('signup.html', result="The database couldnt create the user", title='Signup')
                    #If the users account was created then return them to the login page
                    else:
                        return redirect(url_for('index'))

    return render_template('signup.html')

@app.route('/home_page', methods=['GET', 'POST'])
def home_page():
    if not session.get('authenticated'):
        return redirect(url_for('index'))
    else:
        #Get ser_id from session
        user_id = session.get("user_id")
        #Get user data from users collection in database
        user = get_users_by_user_id(user_id)
        #If the user isnt found set user to filler name
        if user is None:
            username = "User"
            return render_template('home_page.html', username=username, title='Index')
        #If user exists then make make username variable there actual username
        else:
            username = user["username"]
            return render_template('home_page.html', username=username, title='Index')
        ##Get the data for the homepage here
    return render_template('home_page.html')

@app.route('/ai_chat', methods=['GET', 'POST'])
def ai_chat():
    if not session.get('authenticated'):
        return redirect(url_for('index'))
    else:
        if request.method == 'POST':
            chat = request.form.get("chat_bar")
            if not chat:
                return render_template('ai_chat.html', result="Chat bar cannot be empty.", title='Chat')
            else:
                intent_classifier = query_intent_classifier(chat)
                intent = intent_classifier.get('intent')
                topic = intent_classifier.get('topic')
                if intent is None:
                    return render_template('ai_chat.html', result="The AI was unable to detemine what you wanted based on you chat input", title='Chat')
                else:
                    if intent == "create_module":
                        response = query_module_leader(chat)
                        module_name, directory = query_module_identity_agent(response)
                        file_saved = save_to_obsidian(module_name, directory, response)
                        metadata = metadata_generator(file_saved)
                        #Add intent classifier module name to metadata
                        metadata['topic'] = topic
                        add_metadata(session['user_id'], metadata)
                        if not file_saved:
                            return render_template('ai_chat.html', response=f"The program was unable to save {module_name}.md but the file is: {response}", title='Chat')
                        else:
                            return render_template('ai_chat.html', response=f"The {module_name}.md was saved and can be found in obsidian at: {directory}")
                    if intent == "create_lesson":
                        entry = get_metadata(session['user_id'], topic)
                        if not entry:
                            return render_template('ai_chat.html', response="It appears that you have not created a module specification for this topic yet")
                        else:
                            #Load the module_specification.md so it can be sent to the lecturer ai
                            folder = entry['Directory']
                            file = entry['File_Name']
                            file_path = Path(folder) / file

                            module_specification = file_path.read_text(
                                encoding = "utf-8"
                            )
                            adequate = False
                            lesson_markdown = None

                            while adequate == False:
                                if lesson_markdown is None:
                                    lesson_markdown = query_lecturer(module_specification, chat)
                                    review = query_reviewer(module_specification, lesson_markdown)
                                    adequate = review.get("adequate")
                                    reviewer_comments = review.get("comments")
                                else:
                                    chat = f"The previously generated lesson is:{lesson_markdown}. {chat} taking into consideration: {reviewer_comments}"
                                    lesson_markdown = query_lecturer(module_specification, chat)
                                    review = query_reviewer(module_specification, lesson_markdown)
                                    adequate = review.get("adequate")
                                    reviewer_comments = review.get("comments")

                            file_name = query_file_naming_agent(lesson_markdown)
                            file_saved = save_to_obsidian(file_name, folder, lesson_markdown)
                            metadata = metadata_generator(file_saved)
                            add_metadata(session['user_id'], metadata)
                            if not file_saved:
                                return render_template('ai_chat.html', response=f"The program was unable to save {module_name}.md but the file is: {response}")
                            else:
                                return render_template('ai_chat.html', response=f"The {file_name}.md was saved and can be found in obsidian at: {folder}")
                    if intent == "ask_question":
                        ##############################
                        ###PASS CHAT TO QUESTION AI###
                        ##############################
                        return render_template('ai_chat.html', response="ask_question")
                    if intent == "create_assessment":
                        ###############################
                        ###PASS CHAT TO ASSESMENT AI###
                        ###############################
                        return render_template('ai_chat.html', response="create_assessment")
                    if intent == "unknown":
                        return render_template('ai_chat.html', response="The Intent Classifier struggled to figure out the intent of your request, please try be more specific")
                    else:
                        return render_template('ai_chat.html', response= "The Intent Classifier didnt return a valid intent")
    return render_template('ai_chat.html')

if __name__ == '__main__':
    app.run()
