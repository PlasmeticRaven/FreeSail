"""The guns cast loose, so that they are fired: fog, and guns alone by night from a dark ship. guns.py K"""
import sys; K_=sys.argv[1]; exec(open(K_+'/other.py').read().split("for mi in")[0])
go('fog by night, guns loose, 1.2',[consort(1.2)],['beat to quarters',240,'cast loose the guns',240,'make the signal to heave to'],fog=True)
go('fog by day, guns loose, 1.2',[consort(1.2)],['beat to quarters',240,'cast loose the guns',240,'make the signal to heave to'],fog=True,start='1805-06-12T11:00')
go('guns alone by night, dark, guns loose, 1.8',[consort(1.8)],['beat to quarters',240,'cast loose the guns',240,'make the signal: alter course to starboard'])
go('lights and guns by night, guns loose, 1.8',[consort(1.8)],['beat to quarters',240,'cast loose the guns',240,'make the signal to tack'])
