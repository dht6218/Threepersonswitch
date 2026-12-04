"""Rounded centreline of the ambient car, in map metres (north, east)."""
import math


def rounded_route():
    # Inbound lane south of centre. Outbound lane north of centre. One-way turnaround at east court.
    corners = [(-8,.55,0),(9.58,.55,5.8),(9.58,13,2.4),(12.33,26,3.0),
               (12.33,70.45,5.5),(-22.8,70.45,5.5),(-22.8,88.45,5.5),
               (16.45,88.45,5.7),(16.45,26,3.0),(14.55,14,2.5),
               (14.55,-5.5,6.1),(-39,-5.5,2.2),(-50,-7,2.2),
               (-62.6,-7,4.4),(-62.6,2.1,4.4),(-50,2.1,2.2),(-39,.55,2.2)]
    points=[]
    for i,(x,y,radius) in enumerate(corners):
        px,py,_=corners[i-1]
        nx,ny,_=corners[(i+1)%len(corners)]
        d0,d1=math.hypot(x-px,y-py),math.hypot(nx-x,ny-y)
        a,b=(x-px)/d0,(y-py)/d0
        c,d=(nx-x)/d1,(ny-y)/d1
        turn=math.atan2(a*d-b*c,a*c+b*d)
        if radius==0 or abs(turn)<1e-5:
            points.append((x,y,math.degrees(math.atan2(b,a))))
            continue
        trim=min(radius*math.tan(abs(turn)/2),d0*.49,d1*.49)
        r=trim/math.tan(abs(turn)/2)
        sign=1 if turn>0 else -1
        sx,sy=x-a*trim,y-b*trim
        cx,cy=sx-sign*b*r,sy+sign*a*r
        heading=math.atan2(b,a)
        divisions=max(2,math.ceil(abs(turn)*r/.42))
        for k in range(divisions+1):
            angle=heading+turn*k/divisions
            points.append((cx+sign*math.sin(angle)*r,cy-sign*math.cos(angle)*r,math.degrees(angle)))
    return points+[points[0]]


def build_traffic(u,world,car,folder):
    lib=u.EditorAssetLibrary
    directory="/Game/Environment/ElevatedPlaza/Traffic"
    name="LS_EstateArrival"
    sequence=lib.load_asset(directory+"/"+name) if lib.does_asset_exist(directory+"/"+name) else None
    if not sequence:
        sequence=u.AssetToolsHelpers.get_asset_tools().create_asset(name,directory,u.LevelSequence,u.LevelSequenceFactoryNew())
    for binding in sequence.get_bindings():
        binding.remove()
    sequence.set_display_rate(u.FrameRate(numerator=30,denominator=1))
    binding=sequence.add_possessable(car)
    section=binding.add_track(u.MovieScene3DTransformTrack).add_section()
    channels=section.get_all_channels()
    frames,seconds,unwrapped=0,0.,0.
    previous=None
    for n,e,yaw in rounded_route():
        if previous:
            seconds+=math.hypot(n-previous[0],e-previous[1])/4.0
            frames=max(frames+1,round(seconds*30))
            unwrapped+=(yaw-unwrapped+180)%360-180
        else:
            unwrapped=yaw
        for channel,value in zip(channels,(n*100,e*100,2.9,0.,0.,unwrapped,1.,1.,1.)):
            channel.add_key(u.FrameNumber(frames),value,interpolation=u.MovieSceneKeyInterpolation.LINEAR)
        previous=(n,e)
    section.set_range(0,frames+1)
    sequence.set_playback_start(0)
    sequence.set_playback_end(frames+1)
    actor=u.get_editor_subsystem(u.EditorActorSubsystem).spawn_actor_from_class(u.LevelSequenceActor,u.Vector())
    actor.set_actor_label("Estate_TrafficLoop")
    actor.set_folder_path(folder)
    actor.set_sequence(sequence)
    settings=actor.get_editor_property("playback_settings")
    settings.set_editor_property("auto_play",True)
    loops=settings.get_editor_property("loop_count")
    loops.set_editor_property("value",-1)
    settings.set_editor_property("loop_count",loops)
    actor.set_editor_property("playback_settings",settings)
    if not lib.save_loaded_asset(sequence,False):
        raise RuntimeError("Cannot save traffic sequence")
