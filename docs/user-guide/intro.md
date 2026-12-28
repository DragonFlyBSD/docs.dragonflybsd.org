# Introduction

DragonFly BSD belongs to the same class of operating systems as other
BSD-derived systems and Linux.
It is based on the same UNIX ideals and APIs and shares ancestor code with other
BSD operating systems, but has grown in a different direction from FreeBSD,
NetBSD and OpenBSD.

## Main features

### HAMMER2

HAMMER2 is DragonFly's modern filesystem. It provides instant snapshots, which
can also be mounted writable, as well as compression and deduplication.

### Multiprocessor scalability

Much of the work done since the project began has gone into making the kernel
scale on machines with many CPUs.
Most of the original code base has been rewritten with that goal, including the
VFS caches, process and thread handling, storage, networking and memory
management.
Simpler locking in the larger subsystems makes them less prone to deadlocks.

### Virtual kernels

A virtual kernel is a full DragonFly kernel that runs as a user process. It is
useful for kernel development and debugging, and for managing resources.

!!! note

    Support for virtual kernels was removed in DragonFly 6.0 and is due to
    return in 6.6. They do not work in the 6.4 releases.

### Storage

- **swapcache** uses swap space on a solid-state drive (SSD) to cache filesystem
  data and metadata, which can speed up systems whose main storage is slower.
- The AHCI and NVMe drivers are written natively for DragonFly.
- DEVFS provides stable device names, so a disk can be referred to by its serial
  number.
- A partial implementation of Device Mapper provides volume management and
  encryption.
- TMPFS and NULLFS are designed to perform well under heavy use. NULLFS does not
  need to replicate directory or file vnodes.

### Base system services

- **DNTPD** is DragonFly's own NTP client, which keeps the system clock accurate.
- **DMA** is a small mail transport agent for systems that do not need something
  larger such as Postfix or Sendmail.

### Third-party software

The DPorts system provides thousands of applications, both as binary packages
and as source to build yourself. It is based on the FreeBSD Ports Collection.

## Community

The DragonFly BSD community is made up of users and developers. It takes a
pragmatic approach to development and is willing to drop legacy code when that
makes sense.

To take part, join the
[mailing lists](https://www.dragonflybsd.org/mailinglists/) or look through the
[bug tracker](https://bugs.dragonflybsd.org/).
