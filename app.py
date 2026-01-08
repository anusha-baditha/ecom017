from flask import Flask,redirect,url_for,render_template,request,session,flash,make_response,jsonify
from flask_session import Session
from otp import genotp
from werkzeug.utils import secure_filename #it checks where filename consists of extra values like /,#,etc
from cmail import send_mail
from stoken import endata,dndata
import bcrypt
import os
import razorpay
import pdfkit
import re
from mysql.connector import (connection)
client=razorpay.Client(auth=("rzp_test_Ry6kUuCToGLHZW", "7htdaHlVlg9HXCRtcR9kTmH5"))
mydb=connection.MySQLConnection(user='root',host='localhost',password='admin',database='ecom017')
Base_DIR=os.path.abspath(os.path.dirname(__file__))

UPLOAD_FOLDER=os.path.join(Base_DIR,'static','uploads')

ALLOWED_EXTENSIONS={'jpg','png','jpeg','gif','webp'}
MAX_CONTENT_LENGTH=6 * 1024 *1024 #6B
os.makedirs(UPLOAD_FOLDER,exist_ok=True)
app=Flask(__name__)
config = pdfkit.configuration(wkhtmltopdf=r'C:/Program Files/wkhtmltopdf/bin/wkhtmltopdf.exe')
app.config['SESSION_TYPE']='filesystem'
app.config['UPLOAD_FOLDER']=UPLOAD_FOLDER
app.config['MAX_CONTENT_LENGTH']=MAX_CONTENT_LENGTH
Session(app)
app.secret_key='Code@123'

@app.route('/')
def index():
    return render_template('welcome.html')
@app.route('/home')
def home():
    try:
        cursor=mydb.cursor(buffered=True)
        cursor.execute('select bin_to_uuid(itemid),item_name,item_desc,item_about,item_cost,item_quantity,item_category,filename from items')
        allitem_data=cursor.fetchall() #[(itemid,name..),(),()]
        cursor.close()
    except Exception as e:
        app.logger.exception(f'Could not get item details {e}')
        flash('Could not get item details')
        return redirect(url_for('home'))
    else:
        return render_template('index.html',allitem_data=allitem_data)
@app.route('/admincreate',methods=['GET','POST'])
def admincreate():
    if request.method=='POST':
        username=request.form.get('username').strip()
        useremail=request.form.get('email').strip()
        userpassword=request.form.get('password').strip()
        useraddress=request.form.get('address').strip()
        agree=request.form.get('agree').strip()
        gotp=genotp()
        userdata={'username':username,'useremail':useremail,'userpassword':userpassword,'useraddress':useraddress,'useragree':agree,'serverotp':gotp}
        subject=f'Admin Registration for Ecommei'
        body=f'use the given otp {gotp}'
        send_mail(subject=subject,body=body,to=useremail)
        flash('OTP has been sent to given mail')
        return redirect(url_for('otpverify',data=endata(userdata)))
    return render_template('admincreate.html')
@app.route('/otpverify/<data>',methods=['GET','POST'])
def otpverify(data):
    try:
        user_details=dndata(data)
    except Exception as e:
        print(e)
        flash('could not verify the otp')
        return redirect(url_for('admincreate'))
    else:
        if request.method=='POST':
            userotp=request.form.get('otp').strip()
            if userotp==user_details['serverotp']:
                try:
                    password=user_details['userpassword'].encode('utf-8')
                    hashpassword=bcrypt.hashpw(password,bcrypt.gensalt())
                    print(hashpassword)
                    cursor=mydb.cursor(buffered=True)
                    cursor.execute('insert into admindata(adminid,username,useremail,userpassword,useraddress,agree) values(uuid_to_bin(uuid()),%s,%s,%s,%s,%s)',[user_details['username'],user_details['useremail'],hashpassword,user_details['useraddress'],user_details['useragree']])
                    mydb.commit()
                    cursor.close()
                except Exception as e:
                    print(e)
                    flash('could not store data')
                    return redirect(url_for('admincreate'))
                else:
                    return redirect(url_for('adminlogin'))
            else:
                flash('OTP was wrong')
                return redirect(url_for('otpverify',data=data))
    return render_template('adminotp.html')
@app.route('/adminlogin',methods=['GET','POST'])
def adminlogin():
    if request.method=='POST':
        login_email=request.form.get('email').strip()
        login_password=request.form.get('password').strip()
        try:
            cursor=mydb.cursor(buffered=True)
            cursor.execute('select count(*) from admindata where useremail=%s',[login_email])
            count_email=cursor.fetchone()[0]
            cursor.close()
        except Exception as e:
            app.logger.exception(f'Could not verify Email {e}')
            flash('could not verify emailid')
            return redirect(url_for('adminlogin'))
        else:
            if count_email==1:
                try:
                    cursor=mydb.cursor(buffered=True)
                    cursor.execute('select userpassword from admindata where useremail=%s',[login_email])
                    stored_password=cursor.fetchone()[0]
                except Exception as e:
                    app.logger.exception('Could not verify password')
                    flash('could not verify password')
                    return redirect(url_for('adminlogin'))
                else:
                    if bcrypt.checkpw(login_password.encode('utf-8'),stored_password):
                        session['admin']=login_email #session={'admin':'anusha@codegnan.com'}
                        return redirect(url_for('admindashboard'))
                    else:
                        flash('password was wrong')
                        return redirect(url_for('adminlogin'))
            elif count_email==0:
                flash('Email not found pls check')
                return redirect(url_for('adminlogin'))
    return render_template('adminlogin.html')
@app.route('/admindashboard')
def admindashboard():
    if session.get('admin'):
        return render_template('adminpanel.html')
    else:
        flash('pls login first')
        return redirect(url_for('adminlogin'))
def allowed_file(filename:str)->bool:
    return '.' in filename and filename.rsplit('.')[-1].lower() in ALLOWED_EXTENSIONS

@app.route('/additem',methods=['GET','POST'])
def additem():
    if session.get('admin'):
        if request.method=='POST':
            item_name =request.form.get('title').strip()
            item_desc=request.form.get('Description').strip()
            item_about=request.form.get('About_item').strip()
            item_quantity=request.form.get('quantity').strip()
            item_price=request.form.get('price').strip()
            item_category=request.form.get('category').strip()
            item_image=request.files.get('file')
            print(item_image)
            print(item_image.filename)
            filename=None
            if item_image and item_image.filename:
                if not allowed_file(item_image.filename):
                    flash("File type not allowed: png,jpg,webp,gif")
                    return redirect(url_for('additem'))
                orig_secure=secure_filename(item_image.filename)
                ext=os.path.splitext(orig_secure)[1] #'anusha.txt'-->[.,txt]
                filename=genotp()+ext #'S5eN5n.txt'
                save_path=os.path.join(app.config['UPLOAD_FOLDER'],filename)
                try:
                    item_image.save(save_path)
                except Exception as e:
                    app.logger.exception(f'Failed to save upload file {e}')
                    flash('Failed to save upload file')
                    return redirect(url_for('additem'))
            # Insert item data in DB
            try:
                cursor=mydb.cursor(buffered=True)
                cursor.execute('select adminid from admindata where useremail=%s',[session.get('admin')])
                user=cursor.fetchone()[0]
                cursor.execute('insert into items(itemid,item_name,item_desc,item_about,item_cost,item_quantity,item_category,filename,added_by) values(uuid_to_bin(uuid()),%s,%s,%s,%s,%s,%s,%s,%s)',[item_name,item_desc,item_about,item_price,item_quantity,item_category,filename,user])
                mydb.commit()
                cursor.close()
            except Exception as e:
                app.logger.exception(f'DB insert fail{e}')
                flash('Could not store item detals')
                if filename:
                    try:
                        os.remove(save_path)
                    except Exception:
                        flash('could not remove save file')
                return redirect(url_for('additem'))
            else:
                flash('item details added successfully')
                return redirect(url_for('additem'))
        return render_template('additem.html')
    else:
        flash('pls login to add item')
        return redirect(url_for('adminlogin'))
@app.route('/viewallitems')
def viewallitems():
    if session.get('admin'):
        try:
            cursor=mydb.cursor(buffered=True)
            cursor.execute('select adminid from admindata where useremail=%s',[session.get('admin')])
            user=cursor.fetchone()[0]
            if user:
                cursor.execute('select bin_to_uuid(itemid),item_name,item_desc,item_about,item_cost,item_quantity,item_category,filename from items where added_by=%s',[user])
                allitems_data=cursor.fetchall() #[(),()]
                print(allitems_data)
                cursor.close()
                return render_template('viewall_items.html',allitems_data=allitems_data)
            else:
                flash('could not verify user details')
                return redirect(url_for('admindashboard'))
        except Exception as e:
            app.logger.exception(f'Could not get item details {e}')
            flash('Could not get item details')
            return redirect(url_for('admindashboard'))
    else:
        flash('pls login to view all items')
        return redirect(url_for('adminlogin'))
@app.route('/view_item/<itemid>')
def view_item(itemid):
    if session.get('admin'):
        try:
            cursor=mydb.cursor(buffered=True)
            cursor.execute('select adminid from admindata where useremail=%s',[session.get('admin')])
            user=cursor.fetchone()[0]
            if user:
                cursor.execute('select bin_to_uuid(itemid),item_name,item_desc,item_about,item_cost,item_quantity,item_category,filename from items where added_by=%s and itemid=uuid_to_bin(%s)',[user,itemid])
                storeditem_data=cursor.fetchone() #(itemid,name..),
                cursor.close()
                return render_template('view_item.html',storeditem_data=storeditem_data)
            else:
                flash('could not verify user details')
                return redirect(url_for('admindashboard'))
        except Exception as e:
            app.logger.exception(f'Could not get item details {e}')
            flash('Could not get item details')
            return redirect(url_for('admindashboard'))
    else:
        flash('pls login to view all items')
        return redirect(url_for('adminlogin'))
@app.route('/deleteitem/<itemid>')
def deleteitem(itemid):
    if session.get('admin'):
        try:
            cursor=mydb.cursor(buffered=True)
            cursor.execute('select adminid from admindata where useremail=%s',[session.get('admin')])
            user=cursor.fetchone()[0]
            if user:
                cursor.execute('select bin_to_uuid(itemid),item_name,item_desc,item_about,item_cost,item_quantity,item_category,filename from items where added_by=%s and itemid=uuid_to_bin(%s)',[user,itemid])
                storeditem_data=cursor.fetchone() #(itemid,name..),
                cursor.close()
                try:
                    remove_path=os.path.join(app.config['UPLOAD_FOLDER'],storeditem_data[7])
                    if remove_path:
                        os.remove(remove_path)
                    else:
                        flash('file not found')
                        return redirect(url_for('viewallitems'))
                except Exception as e:
                    print(e)
                    flash('Could not delete the item in static ')
                    return redirect(url_for('viewallitems'))                        
            else:
                flash('could not verify user details')
                return redirect(url_for('admindashboard'))
        except Exception as e:
            app.logger.exception(f'Could not get item details {e}')
            flash('Could not get item details')
            return redirect(url_for('admindashboard'))
        try:
            cursor=mydb.cursor(buffered=True)
            cursor.execute('select adminid from admindata where useremail=%s',[session.get('admin')])
            user=cursor.fetchone()[0]
            if user:
                cursor.execute('delete from items where added_by=%s and itemid=uuid_to_bin(%s)',[user,itemid])
                mydb.commit()
                cursor.close()
                flash('item deleted successfuly')
                return redirect(url_for('viewallitems'))
            else:
                flash('could not verify user details')
                return redirect(url_for('admindashboard'))
        except Exception as e:
            app.logger.exception(f'Could not delete item details {e}')
            flash('Could not delete item details')
            return redirect(url_for('admindashboard'))
    else:
        flash('pls login first to delete item')
        return redirect(url_for('adminlogin'))
@app.route('/updateitem/<itemid>',methods=['GET','POST'])
def updateitem(itemid):
    if session.get('admin'):
        try:
            cursor=mydb.cursor(buffered=True)
            cursor.execute('select adminid from admindata where useremail=%s',[session.get('admin')])
            user=cursor.fetchone()[0]
            if user:
                cursor.execute('select bin_to_uuid(itemid),item_name,item_desc,item_about,item_cost,item_quantity,item_category,filename from items where added_by=%s and itemid=uuid_to_bin(%s)',[user,itemid])
                storeditem_data=cursor.fetchone() #(itemid,name..),
                cursor.close()
            else:
                flash('could not verify user details')
                return redirect(url_for('admindashboard'))
        except Exception as e:
            app.logger.exception(f'Could not get item details {e}')
            flash('Could not get item details')
            return redirect(url_for('admindashboard'))
        else:
            if request.method=='POST':
                updateditem_name =request.form.get('title').strip()
                updateditem_desc=request.form.get('Description').strip()
                updateditem_about=request.form.get('About_item').strip()
                updateditem_quantity=request.form.get('quantity').strip()
                updateditem_price=request.form.get('price').strip()
                updateditem_category=request.form.get('category').strip()
                updateditem_image=request.files.get('file')
                filename=updateditem_image.filename
                print(filename)
                if filename=='':
                    filename=storeditem_data[7]
                if updateditem_image and updateditem_image.filename:
                    if not allowed_file(updateditem_image.filename):
                        flash("File type not allowed: png,jpg,webp,gif")
                        return redirect(url_for('updateitem',itemid=itemid))
                    orig_secure=secure_filename(updateditem_image.filename)
                    ext=os.path.splitext(orig_secure)[1] #'anusha.txt'-->[.,txt]
                    filename=genotp()+ext #'S5eN5n.txt'
                    save_path=os.path.join(app.config['UPLOAD_FOLDER'],filename)
                    try:
                        updateditem_image.save(save_path)
                        remove_path=os.path.join(app.config['UPLOAD_FOLDER'],storeditem_data[7])
                        os.remove(remove_path)
                    except Exception as e:
                        app.logger.exception(f'Failed to update upload file {e}')
                        flash('Failed to update upload file')
                        return redirect(url_for('updateitem',itemid=itemid))
                # Insert item data in DB
                try:
                    cursor=mydb.cursor(buffered=True)
                    cursor.execute('select adminid from admindata where useremail=%s',[session.get('admin')])
                    user=cursor.fetchone()[0]
                    cursor.execute('update items set item_name=%s,item_desc=%s,item_about=%s,item_cost=%s,item_quantity=%s,item_category=%s,filename=%s where added_by=%s and itemid=uuid_to_bin(%s)',[updateditem_name,updateditem_desc,updateditem_about,updateditem_price,updateditem_quantity,updateditem_category,filename,user,itemid])
                    mydb.commit()
                    cursor.close()
                except Exception as e:
                    app.logger.exception(f'DB insert fail{e}')
                    flash('Could not update item detals')
                    if filename:
                        try:
                            os.remove(save_path)
                        except Exception:
                            flash('could not remove save file')
                    return redirect(url_for('updateitem',itemid=itemid))
                else:
                    flash('item details updated successfully')
                    return redirect(url_for('updateitem',itemid=itemid))
            return render_template('updateitem.html',storeditem_data=storeditem_data)
        
    else:
        flash('pls login to updateitem')
        return redirect(url_for('adminlogin'))
@app.route('/adminupdate',methods=['GET','POST'])
def adminupdate():
    if session.get('admin'):
        try:
            cursor=mydb.cursor(buffered=True)
            cursor.execute('select adminid,username,useraddress,filename,phone from admindata where useremail=%s',[session.get('admin')])
            admin_data=cursor.fetchone()
            cursor.close()
        except Exception as e:
            app.logger.exception(f'Could not get admin details {e}')
            flash('Could not get admin details')
            return redirect(url_for('admindashboard'))
        else:
            if request.method=='POST':
                updated_username=request.form.get('adminname').strip()
                updated_useraddress=request.form.get('address').strip()
                updated_phone=request.form.get('ph_no').strip()
                updateditem_image=request.files.get('file')
                filename=updateditem_image.filename
                print(filename)
                if filename=='':
                    filename=admin_data[3]
                if updateditem_image and updateditem_image.filename:
                    if not allowed_file(updateditem_image.filename):
                        flash("File type not allowed: png,jpg,webp,gif")
                        return redirect(url_for('admindashboard'))
                    orig_secure=secure_filename(updateditem_image.filename)
                    ext=os.path.splitext(orig_secure)[1] #'anusha.txt'-->[.,txt]
                    filename=genotp()+ext #'S5eN5n.txt'
                    save_path=os.path.join(app.config['UPLOAD_FOLDER'],filename)
                    try:
                        updateditem_image.save(save_path)
                        if admin_data[3]:
                            remove_path=os.path.join(app.config['UPLOAD_FOLDER'],admin_data[3])
                            os.remove(remove_path)
                    except Exception as e:
                        app.logger.exception(f'Failed to update upload file {e}')
                        flash('Failed to update upload file')
                        return redirect(url_for('admindashboard'))
                # Insert item data in DB
                try:
                    cursor=mydb.cursor(buffered=True)
                    cursor.execute('select adminid from admindata where useremail=%s',[session.get('admin')])
                    user=cursor.fetchone()[0]
                    cursor.execute('update admindata set username=%s,useraddress=%s,filename=%s,phone=%s where adminid=%s',[updated_username,updated_useraddress,filename,updated_phone,user])
                    mydb.commit()
                    cursor.close()
                except Exception as e:
                    app.logger.exception(f'DB insert fail{e}')
                    flash('Could not update admin detals')
                    if filename:
                        try:
                            os.remove(save_path)
                        except Exception:
                            flash('could not remove save file')
                    return redirect(url_for('admindashboard'))
                else:
                    flash('admin details updated successfully')
                    return redirect(url_for('adminupdate'))
            return render_template('adminupdate.html',admin_data=admin_data)
        
    else:
        flash('pls login to updateitem')
        return redirect(url_for('adminlogin'))
@app.route('/adminlogout')
def adminlogout():
    if session.get('admin'):
        session.pop('admin')
        return redirect(url_for('adminlogin'))
    else:
        flash('pls login to logout')
        return redirect(url_for('adminlogin'))
@app.route('/usercreate',methods=['GET','POST'])
def usercreate():
    if request.method=='POST':
        username=request.form.get('name').strip()
        useremail=request.form.get('email').strip()
        userpassword=request.form.get('password').strip()
        useraddress=request.form.get('address').strip()
        gender=request.form.get('usergender').strip()
        userphone=request.form.get('phone_no').strip()
        try:
            cursor=mydb.cursor(buffered=True)
            cursor.execute('select count(*) from userdata where useremail=%s',[useremail])
            count_email=cursor.fetchone()[0]
            cursor.close()
        except Exception as e:
            print(e)
            flash('Could verify email')
            return redirect(url_for('home'))
        else:
            if count_email==0:
                gotp=genotp()
                userdata={'username':username,'useremail':useremail,'userpassword':userpassword,'useraddress':useraddress,'usergender':gender,'userphone':userphone,'serverotp':gotp}
                subject=f'User Registration for Ecommei'
                body=f'use the given otp {gotp}'
                send_mail(subject=subject,body=body,to=useremail)
                flash('OTP has been sent to given mail')
                return redirect(url_for('userotpverify',data=endata(userdata)))
            elif count_email==1:
                flash('Email already existed')
                return redirect(url_for('home'))
    return render_template('usersignup.html')
@app.route('/userotpverify/<data>',methods=['GET','POST'])
def userotpverify(data):
    try:
        user_details=dndata(data)
    except Exception as e:
        print(e)
        flash('could not verify the otp')
        return redirect(url_for('usercreate'))
    else:
        if request.method=='POST':
            userotp=request.form.get('otp').strip()
            if userotp==user_details['serverotp']:
                try:
                    password=user_details['userpassword'].encode('utf-8')
                    hashpassword=bcrypt.hashpw(password,bcrypt.gensalt())
                    print(hashpassword)
                    cursor=mydb.cursor(buffered=True)
                    cursor.execute('insert into userdata(userid,username,useremail,password,gender,phone_num,address) values(uuid_to_bin(uuid()),%s,%s,%s,%s,%s,%s)',[user_details['username'],user_details['useremail'],hashpassword,user_details['usergender'],user_details['userphone'],user_details['useraddress']])
                    mydb.commit()
                    cursor.close()
                except Exception as e:
                    print(e)
                    flash('could not store data')
                    return redirect(url_for('usercreate'))
                else:
                    return redirect(url_for('userlogin'))
            else:
                flash('OTP was wrong')
                return redirect(url_for('userotpverify',data=data))
    return render_template('userotp.html')
@app.route('/userlogin',methods=['GET','POST'])
def userlogin():
    if request.method=='POST':
        login_email=request.form.get('email').strip()
        login_password=request.form.get('password').strip()
        try:
            cursor=mydb.cursor(buffered=True)
            cursor.execute('select count(*) from userdata where useremail=%s',[login_email])
            count_email=cursor.fetchone()[0]
            cursor.close()
        except Exception as e:
            app.logger.exception(f'Could not verify Email {e}')
            flash('could not verify emailid')
            return redirect(url_for('userlogin'))
        else:
            if count_email==1:
                try:
                    cursor=mydb.cursor(buffered=True)
                    cursor.execute('select password from userdata where useremail=%s',[login_email])
                    stored_password=cursor.fetchone()[0]
                except Exception as e:
                    app.logger.exception('Could not verify password')
                    flash('could not verify password')
                    return redirect(url_for('userlogin'))
                else:
                    if bcrypt.checkpw(login_password.encode('utf-8'),stored_password):
                        session['user']=login_email #session={'admin':'anusha@codegnan.com'}
                        if not session.get(login_email):
                            session[login_email]={} #session={'admin':'anusha@codegnan.com','user':'anusha@codegnan.com','anusha@codegnan.com':{}}
                        return redirect(url_for('home'))
                    else:
                        flash('password was wrong')
                        return redirect(url_for('userlogin'))
            elif count_email==0:
                flash('Email not found pls check')
                return redirect(url_for('userlogin'))
    return render_template('userlogin.html')
@app.route('/addcart/<itemid>')
def addcart(itemid):
    if session.get('user'):
        try:
            cursor=mydb.cursor(buffered=True)
            cursor.execute('select bin_to_uuid(itemid),item_name,item_desc,item_about,item_cost,item_quantity,item_category,filename from items where itemid=uuid_to_bin(%s)',[itemid])
            storeditem_data=cursor.fetchone() #(itemid,name..),
            cursor.close()
        except Exception as e:
            app.logger.exception(f'Could not get item details {e}')
            flash('Could not get item details')
            return redirect(url_for('home'))
        else:
            print(session)
            if itemid not in session[session.get('user')]:
                session[session.get('user')][itemid]=[storeditem_data[1],1,storeditem_data[4],storeditem_data[6],storeditem_data[7]]
                session.modified=True
                print(session)
                flash('item added to cart')
                return redirect(url_for('home'))
            else:
                session[session.get('user')][itemid][1]+=1
                session.modified=True
                print(session)
                flash('Item already in cart')
                return redirect(url_for('home'))       
    else:
        flash('pls login first')
        return redirect(url_for('userlogin'))
@app.route('/userlogout')
def userlogout():
    if session.get('user'):
        session.pop('user')
        flash('you have been logged out successfully')
        return redirect(url_for('home'))
    else:
        flash('pls login first')
        return redirect(url_for('userlogin'))
@app.route('/viewcart')
def viewcart():
    if session.get('user'):
        cart=session.get(session.get('user'))
        #-------------Remove temp single buy item
        if 'single_buy' in session[session.get('user')]:
            session[session.get('user')].pop('single_buy')
            session.modified=True
        print(cart.items())
        if not cart:
            flash('No items in Cart')
            return redirect(url_for('home'))
        subtotal=0 #657+378
        for i,j in cart.items():
            item_name=j[0]
            item_price=j[2]
            item_quantity=j[1]
            item_category=j[3]
            item_image=j[4]
            subtotal +=int(item_price)*int(item_quantity)
        delivery=40
        tax=round(subtotal*0.05,2)
        grand_total=subtotal+delivery+tax
        return render_template('cart.html',items=cart,tax=tax,delivery=delivery,grand_total=grand_total,items_total=subtotal)
    else:
        flash('pls login first')
        return redirect(url_for('userlogin'))
@app.route('/updatecart/<itemid>',methods=['POST'])
def updatecart(itemid):
    if session.get('user'):
        updated_quantity=int(request.form.get('quantity'))
        cart=session.get(session.get('user'))
        if itemid in cart:
            session.get(session.get('user'))[itemid][1]=updated_quantity
            flash(f'item updated successfully')
            return redirect(url_for('viewcart'))
        else:
            flash('item not in cart')
            return redirect(url_for('home'))
    else:
        flash('pls login first')
        return redirect(url_for('userlogin'))
@app.route('/removecart/<itemid>')
def removecart(itemid):
    if session.get('user'):
        cart=session.get(session.get('user'))
        if itemid in cart:
            session.get(session.get('user')).pop(itemid)
            flash(f'item removed from cart')
            return redirect(url_for('viewcart'))
        else:
            flash('item not in cart')
            return redirect(url_for('home'))
    else:
        flash('pls login first')
        return redirect(url_for('userlogin'))
@app.route('/desc_item/<itemid>')
def desc_item(itemid):
    try:
        cursor=mydb.cursor(buffered=True)
        cursor.execute('select bin_to_uuid(itemid),item_name,item_desc,item_about,item_cost,item_quantity,item_category,filename from items where itemid=uuid_to_bin(%s)',[itemid])
        storeditem_data=cursor.fetchone() #(itemid,name..),
        cursor.close()
    except Exception as e:
        app.logger.exception(f'Could not get item details {e}')
        flash('Could not get item details')
        return redirect(url_for('home'))
    else:
        return render_template('desc.html',storeditem_data=storeditem_data)
@app.route('/category/<ctype>')
def category(ctype):
    try:
        cursor=mydb.cursor(buffered=True)
        cursor.execute('select bin_to_uuid(itemid),item_name,item_desc,item_about,item_cost,item_quantity,item_category,filename from items where item_category=%s',[ctype])
        storeditem_data=cursor.fetchall() #(itemid,name..),
        print(storeditem_data)
        cursor.close()
    except Exception as e:
        app.logger.exception(f'Could not get item details {e}')
        flash('Could not get item details')
        return redirect(url_for('home'))
    else:
        return render_template('dashboard.html',storeditem_data=storeditem_data)
@app.route('/pay_cart',methods=['GET','POST'])
def pay_cart():
    if not session.get('user'):
        flash('pls login to buy ')
        return redirect(url_for('userlogin'))
    try:
        #Fetch all items from cart
        cart=session.get(session.get('user'))
        #check if single_buy
        if 'single_buy' in session[session.get('user')]:
            cart=session[session.get('user')]['single_buy']
        if not cart:
            flash('No items in Cart')
            return redirect(url_for('home'))
        subtotal=0 #657+378
        cart_items=[]
        for i,j in cart.items():
            item_name=j[0]
            item_price=j[2]
            item_quantity=j[1]
            item_category=j[3]
            item_image=j[4]
            subtotal +=int(item_price)*int(item_quantity)
            cart_items.append({
                'id':i,
                'name':item_name,
                'price':item_price,
                'qty':item_quantity,
                'img':item_image,
                'category':item_category,
                'subtotal':subtotal
            })
        delivery=40
        tax=round(subtotal*0.05,2)
        grand_total=subtotal+delivery+tax
        razorpay_amount=int(grand_total*100) #convert the gt into paise
        #create order in razorpay
        order=client.order.create({
            "amount":razorpay_amount ,
            "currency": "INR",
            "receipt": f"{session.get('user')}",
            "payment_capture":"1"
            })
        print('order created')
        return render_template('pay.html',grand_total=grand_total,order=order,subtotal=subtotal,tax=tax,delivery=delivery,cart_items=cart_items)
    except Exception as e:
        print(e)
        flash('could not create order')
        return redirect(url_for('home'))
@app.route('/success_cart',methods=['POST'])
def success_cart():
    try:
        payment_id=request.form['razorpay_payment_id']
        order_id=request.form['razorpay_order_id']
        signature=request.form['razorpay_signature']
        amount=request.form['grand_total']
        #verify payment signature
        params_dict={
            'razorpay_order_id':order_id,
            'razorpay_payment_id':payment_id,
            'razorpay_signature':signature
        }
        try:
            client.utility.verify_payment_signature(params_dict)
        except Exception as e:
            print(e)
            flash('Could not verify the razorpay payment details')
            return redirect(url_for('home'))
        else:
            cart=session.get(session.get('user'))
            if 'single_buy' in session[session.get('user')]:
                cart=session[session.get('user')]['single_buy']
            if not cart:
                flash('No items in Cart')
                return redirect(url_for('home'))
            subtotal=0 #657+378
            cart_items=[]
            for i,j in cart.items():
                item_name=j[0]
                item_price=j[2]
                item_quantity=j[1]
                item_category=j[3]
                item_image=j[4]
                subtotal +=int(item_price)*int(item_quantity)
                cart_items.append({
                    'id':i,
                    'name':item_name,
                    'price':item_price,
                    'qty':item_quantity,
                    'img':item_image,
                    'category':item_category,
                    'subtotal':subtotal
                    })
            delivery=40
            tax=round(subtotal*0.05,2)
            grand_total=subtotal+delivery+tax
            #------- save order details in orders table
            try:
                cursor=mydb.cursor(buffered=True)
                cursor.execute('select userid from userdata where useremail=%s',[session.get('user')])
                user=cursor.fetchone()[0]
                cursor.execute('insert into orders(razorpay_orderid,razorpay_paymentid,user,total_amount,delivery,tax,grand_total) values(%s,%s,%s,%s,%s,%s,%s)',[order_id,payment_id,user,subtotal,delivery,tax,grand_total])
                order_table_id=cursor.lastrowid
                insert_item_details='''insert into order_items(order_id,itemid,item_name,item_price,quantity,subtotal,item_category,img_name) 
                values(%s,uuid_to_bin(%s),%s,%s,%s,%s,%s,%s)'''
                for itemid,data in cart.items():
                    item_name=data[0]
                    item_price=data[2]
                    item_quantity=data[1]
                    item_category=data[3]
                    item_image=data[4]
                    subtotal =int(item_price)*int(item_quantity)
                    cursor.execute(insert_item_details,[order_table_id,itemid,item_name,item_price,item_quantity,subtotal,item_category,item_image])
                mydb.commit()
                cursor.close()
            except Exception as e:
                print(e)
                flash('Could not store order details')
                return redirect(url_for('home'))
            else:
                #clear session data after [payment]
                session[session.get('user')]={}
                #----------Remove temp single item data-----------
                if 'single_buy' in session[session.get('user')]:
                    session[session.get('user')].pop('single_buy')
                flash('Order placed successfully')
                return redirect(url_for('home'))
    except Exception as e:
        flash('could place order')
        return redirect(url_for('home'))
@app.route('/myorders')
def myorders():
    if session.get('user'):
        try:
            cursor=mydb.cursor(buffered=True)
            cursor.execute('select userid from userdata where useremail=%s',[session.get('user')])
            user=cursor.fetchone()[0] 
            cursor.execute('select id,razorpay_orderid,razorpay_paymentid,user,total_amount,delivery,tax,grand_total,status,created_at from orders where user=%s',[user])
            myorderlist=cursor.fetchall()
            cursor.close()
        except Exception as e:
            print(e)
            flash('clount not order list')
            return redirect(url_for('home'))
        else:
            return render_template('myorders.html',order_data=myorderlist)
    else:
        flash('pls login to check orders')
        return redirect(url_for('home'))
@app.route('/order_details/<ordid>')
def order_details(ordid):
    if session.get('user'):
        try:
            cursor=mydb.cursor(buffered=True)
            cursor.execute('select id,razorpay_orderid,razorpay_paymentid,user,total_amount,delivery,tax,grand_total,status,created_at from orders where id=%s',[ordid]) 
            order_data=cursor.fetchone()
            cursor.execute('select order_id,itemid,item_name,item_price,quantity,subtotal,item_category,img_name from order_items where order_id=%s',[ordid])
            order_details=cursor.fetchall()
            cursor.close()
        except Exception as e:
            print(e)
            flash('Could not fetch order details')
            return redirect(url_for('myorders'))
        else:
            return render_template('order_details.html',orders_itemsdata=order_details,order_data=order_data)
    else:
        flash('pls login to check order details')
        return redirect(url_for('home'))
@app.route('/invoice/<ordid>')
def invoice(ordid):
    if session.get('user'):
        try:
            cursor=mydb.cursor(buffered=True)
            cursor.execute('select id,razorpay_orderid,razorpay_paymentid,user,total_amount,delivery,tax,grand_total,status,created_at from orders where id=%s',[ordid]) 
            order_data=cursor.fetchone()
            cursor.execute('select order_id,itemid,item_name,item_price,quantity,subtotal,item_category,img_name from order_items where order_id=%s',[ordid])
            order_details=cursor.fetchall()
            cursor.close()
        except Exception as e:
            print(e)
            flash('Could not fetch order details')
            return redirect(url_for('myorders'))
        else:
            html=render_template('invoice.html',orders_itemsdata=order_details,order_data=order_data)
            # 2. Convert the HTML string to PDF
            # Pass the configuration object if you defined a custom path
            pdf = pdfkit.from_string(html, False, configuration=config)

            # 3. Create a response to send the PDF to the user
            response = make_response(pdf)
            # Set headers to display "inline" (in browser) or "attachment" (download file)
            response.headers["Content-Type"] = "application/pdf"
            response.headers["Content-Disposition"] = "inline; filename=output.pdf"
    
            return response

    else:
        flash('pls login to check order details')
        return redirect(url_for('home'))
@app.route('/search',methods=['POST'])
def search():
    if session.get('user'):
        search_data=request.form.get('q').strip()
        strg=['A-Z0-9a-z']
        pattern=re.compile(f'^{strg}',re.IGNORECASE)
        if pattern.match(search_data):
            try:
                cursor=mydb.cursor(buffered=True)
                cursor.execute('select bin_to_uuid(itemid),item_name,item_desc,item_about,item_cost,item_quantity,item_category,filename from items where item_name like %s or item_category like %s or item_desc like %s or item_about like %s or item_cost like %s',[search_data+'%',search_data+'%',search_data+'%',search_data+'%',search_data+'%'])
                search_result=cursor.fetchall()
                cursor.close()
                
            except Exception as e:
                print(e)
                flash('Could not fetch search data')
                return redirect(url_for('home'))
            else:
                return render_template('dashboard.html',storeditem_data=search_result)
        else:
            flash('Search data is invalid')
            return redirect(url_for('dashboard'))
    else:
        flash('pls login first')
        return redirect(url_for('login'))
@app.route('/addreview/<itemid>',methods=['GET','POST'])
def addreview(itemid):
    if session.get('user'):
        if request.method=='POST':
            rating=request.form['rating']
            review_text=request.form['review_text']
            try:
                cursor=mydb.cursor(buffered=True)
                cursor.execute('select userid from userdata where useremail=%s',[session.get('user')])
                user=cursor.fetchone()[0]
                cursor.execute('insert into addreview(rating,reviewtext,userid,itemid) values(%s,%s,%s,uuid_to_bin(%s))',[rating,review_text,user,itemid])
                mydb.commit()
                cursor.close()
            except Exception as e:
                flash('Could not add review')
                return redirect(url_for('desc_item',itemid=itemid))
            else:
                flash('Review added successfully')
                return redirect(url_for('desc_item',itemid=itemid)) 
        return render_template('addreview.html')
    else:
        flash('pls login to add review')
        return redirect(url_for('userlogin'))
@app.route('/readreview/<itemid>')
def readreview(itemid):
    try:
        cursor=mydb.cursor(buffered=True)
        cursor.execute('select * from addreview where itemid=uuid_to_bin(%s)',[itemid])
        review_data=cursor.fetchall()
        cursor.execute('select bin_to_uuid(itemid),item_name,item_desc,item_cost,item_quantity,item_category from items where itemid=uuid_to_bin(%s)',[itemid])
        item_data=cursor.fetchone()
        cursor.close()
    except Exception as e:
        flash('Could not fetch reviews')
        return redirect(url_for('desc_item',itemid=itemid))
    else:
        return render_template('read_review.html',review_data=review_data,item_data=item_data)
@app.route('/buy_now',methods=['POST'])
def buy_now():
    if session.get('user'):
        itemid=request.form['itemid']
        try:
            cursor=mydb.cursor(buffered=True)
            cursor.execute('select bin_to_uuid(itemid),item_name,item_desc,item_about,item_cost,item_quantity,item_category,filename from items where itemid=uuid_to_bin(%s)',[itemid])
            storeditem_data=cursor.fetchone() #(itemid,name..),
            cursor.close()
        except Exception as e:
            app.logger.exception(f'Could not get item details {e}')
            flash('Could not get item details')
            return redirect(url_for('home'))
        else:
            session[session.get('user')]['single_buy']={itemid:[storeditem_data[1],1,storeditem_data[4],storeditem_data[6],storeditem_data[7]]}
            session.modified=True
            print(session)
            return redirect(url_for('pay_cart'))            
    else:
        flash('pls login to buy an item')
        return redirect(url_for('userlogin'))       
@app.route('/userforgotpassword',methods=['GET','POST'])
def userforgotpassword():
    if request.method=='POST':
        useremail=request.form.get('email').strip()
        try:
            cursor=mydb.cursor(buffered=True)
            cursor.execute('select count(*) from userdata where useremail=%s',[useremail])
            count_email=cursor.fetchone()[0]
            cursor.close()
        except Exception as e:
            print(e)
            flash('Could verify email')
            return redirect(url_for('home'))
        else:
            if count_email==1:
                subject=f'forgot password Reset link  for Ecommei'
                body=f"use the given link{url_for('usernewpassword',data=endata(useremail),_external=True)} "
                send_mail(subject=subject,body=body,to=useremail)
                flash('resetlink has been  sent to given mail')
                return redirect(url_for('userforgotpassword'))
            elif count_email==0:
                flash('Email not existed')
                return redirect(url_for('home'))
    return render_template('userforgot.html')
@app.route('/usernewpassword/<data>',methods=['GET','PUT'])
def usernewpassword(data):
    try:
        user_details=dndata(data) #email
    except Exception as e:
        print(e)
        flash('could not verify the email')
        return redirect(url_for('usernewpassword',data=data))
    else:
        if request.method=='PUT':
            user_npassword=request.get_json('new_password')['new_password']
            print(user_npassword)
            try:
                cursor=mydb.cursor(buffered=True)
                cursor.execute('select count(*) from userdata where useremail=%s',[user_details])
                count_email=cursor.fetchone()[0]

                cursor.close()
            except Exception as e:
                print(e)
                flash('Could not verify email')
                return redirect(url_for('usernewpassword',data=data))
            else:
                if count_email==1:
                    try:
                        update_password=user_npassword.encode('utf-8')
                        hashpassword=bcrypt.hashpw(update_password,bcrypt.gensalt())
                        print(hashpassword)
                        cursor=mydb.cursor(buffered=True)
                        cursor.execute('update userdata set password=%s where useremail=%s',[hashpassword,user_details])
                        mydb.commit()
                        cursor.close()
                    except Exception as e:
                        print(e)
                        flash('could not update data')
                        return redirect(url_for('usernewpassword',data=data))
                    else:
                        return jsonify({"message": "Password reset successful"}), 200
                elif count_email==0:
                    flash('user email not found pls check again')
                    return redirect(url_for('usernewpassword',data=data))
        return render_template('newpassword.html',data=data)    
if __name__=='__main__':
    app.run(debug=True,use_reloader=True)

