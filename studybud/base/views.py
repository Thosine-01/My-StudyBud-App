from django.shortcuts import render, redirect
from django.http import HttpResponse
from django.contrib import messages
from django.contrib.auth.models import User
from django.contrib.auth.decorators import login_required
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.forms import UserCreationForm
from django.db.models import Q
from .models import Room, Topic, Message
from .form import RoomForm

# Create your views here.

def home(request):
    # in the home page i want to display all rooms provided i have not added filter
    q = request.GET.get('q') if request.GET.get('q') != None else ''
    rooms = Room.objects.filter(
        Q(topics__name__icontains=q) | Q(name__icontains=q) | Q(description__icontains=q)
    )
    topics = Topic.objects.all()
    room_count = rooms.count()
    room_message = Message.objects.filter(Q(room__topics__name__icontains=q))
    context = {
        'rooms': rooms,
        'topics': topics,
        'room_count': room_count,
        'room_message': room_message
    }
    return render(request, 'base/home.html', context )

def room(request, pk):
    room = Room.objects.get(id=pk)
    # All the message in a room
    room_messages = room.message_set.all().order_by('-createdDate')
    participants = room.participants.all()

    if request.method == 'POST':
        body = request.POST.get('body')
        messages = Message.objects.create(
            user = request.user,
            room = room,
            body = body
        )
        room.participants.add(request.user)
        return redirect('room', pk=room.id)

    context = {'room': room, 'room_messages':room_messages, 'participants':participants }
    return render(request, 'base/room.html', context)

def userProfile(request, pk):
    user = User.objects.get(id=pk)
    rooms = user.room_set.all()
    room_message = user.message_set.all()
    topics = Topic.objects.all()
    context = {'user': user, 'rooms':rooms, 'room_message': room_message, 'topics':topics}
    return render(request, 'base/profile.html', context)

@login_required(login_url='login')
def createRoom(request):
    form = RoomForm()
    topics = Topic.objects.all()
    #Creating a new Room processing the a crud operation
    # processing our form differently because of our topic list
    if request.method == 'POST':
        print(request.POST)

        topic_name = request.POST.get('topic')
        topic, created = Topic.objects.get_or_create(name=topic_name)
        Room.objects.create(
            host=request.user,
            topics=topic,
            name=request.POST.get('name'),
            description=request.POST.get('description')
        )

        #form = RoomForm(request.POST)
        #if form.is_valid():
            #room = form.save(commit=False)
            #room.host = request.user
            #form.save()
        return redirect('home')
    context = {'form': form, 'topics': topics}
    return render(request, 'base/create_room.html', context)

def UpdateRoom(request, pk):
    #Updating a Room processing the a crud operation
    room = Room.objects.get(id=pk) #getting the value we are updating
    form = RoomForm(instance=room) #instance is used to prepopulate the form with the current room data
    topics = Topic.objects.all()

    if request.user != room.host:
        return HttpResponse('You are not allowed here!')

    if request.method == 'POST':
        form  = RoomForm(request.POST, instance=room)
        if form.is_valid():
            form.save()
            return redirect('home')
    context = {'form': form, 'topics': topics}
    return render(request, 'base/room_form.html', context)
 
@login_required(login_url='login')
def deleteRoom(request, pk):

    #Deleting a Room processing the a crud operation
    room = Room.objects.get(id=pk)

    if request.user != room.host:
        return HttpResponse('You are not allowed here')


    if request.method == 'POST':
        room.delete()
        return redirect('home')

    return render(request, 'base/delete.html', {'obj': room})

@login_required(login_url='login')
def deleteMessage(request, pk):

    #Deleting a Room processing the a crud operation
    message = Message.objects.get(id=pk)

    if request.user != message.user:
        return HttpResponse('You are not allowed here')


    if request.method == 'POST':
        message.delete()
        return redirect('home')

    return render(request, 'base/delete.html', {'obj': message})

def login_user(request):
    page = 'login'
    if request.method == 'POST':
        username = request.POST.get('username').lower()
        password = request.POST.get('password')
        try:
            user = User.objects.get(username=username)
        except:
            messages.error(request, 'User does not exist')
        user = authenticate(request, username=username, password=password)
        if user is not None:
            login(request, user)
            return redirect('home')
        else:
            messages.error(request, 'Username or password is incorrect')

    context = {'page': page}
    return render(request, 'base/login_auth.html', context)

def logoutUser(request):
    logout(request)
    return redirect('home')


def registerUser (request):
    page = 'register'
    form = UserCreationForm()
    #Pass in the user data
    if request.method == 'POST':
        #Throwing the data into the usercreationform
        form = UserCreationForm(request.POST)
        #check if the data is valid
        if form.is_valid():
            user = form.save(commit=False)
    #accessing the user right away
            user.username = user.username.lower()
            user.save()

            login(request, user)
            return redirect('home')
        else:
            messages.error(request, 'An error occured during registration')


    context = {'page': page, 'form':form}
    return render(request, 'base/login_auth.html', context)