import os,time
import errno
if os.name=='nt':
 import msvcrt
 LOCK_EX=1;LOCK_UN=2;LOCK_NB=4
 def flock(f,mode):
  fd=f if isinstance(f,int) else f.fileno()
  os.lseek(fd,0,os.SEEK_SET)
  if mode==LOCK_UN:msvcrt.locking(fd,msvcrt.LK_UNLCK,1);return
  # LK_LOCK retries only ten times; explicit retry matches Unix blocking locks.
  while True:
   try:msvcrt.locking(fd,msvcrt.LK_NBLCK,1);return
   except OSError as exc:
    if exc.errno not in (errno.EACCES, errno.EAGAIN, errno.EDEADLK):raise
    if mode & LOCK_NB:raise BlockingIOError('Arquivo ocupado por outro processo') from exc
    time.sleep(.05)
else:
 from fcntl import flock,LOCK_EX,LOCK_UN,LOCK_NB
