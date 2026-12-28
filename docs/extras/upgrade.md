---
status: new
---

# Upgrading

How to install the latest fixes for your release, or move to a new release. The
system comes first, then the packages.

DragonFly BSD is upgraded by building it from source on your own machine. There
are no binary updates. The build takes a while, but you can keep using the
machine until you install the result.

Run the commands on this page as `root`.

## Before you start

- **Back up your data**, to another disk or machine.
- **Check your version** with `uname -r`.
- **Check the free space.** The source and the build need about 10 GB, in
  `/usr/src` and `/usr/obj`:

    ```sh
    df -h /usr/src /usr/obj /boot
    ```

- **Plan the time.** The build uses all the processors. With 10 of them it takes
  about half an hour; with fewer, expect hours.
- **Have access to the console** if you can. If the new system does not boot, you
  can't fix it over the network.

## Upgrade the system

### 1. Take a snapshot

If you use HAMMER2, this lets you [get files back](../user-guide/config.md#get-a-file-back)
as they were before the upgrade:

```sh
hammer2 snapshot / before-upgrade
```

It does not include `/boot`.

### 2. Get the source

Each release has its own branch, such as `DragonFly_RELEASE_6_4` for 6.4.

=== "No source yet"

    If `/usr/src` does not exist, download the branch you want to install:

    ```sh
    cd /usr
    make src-create-shallow BRANCH=DragonFly_RELEASE_6_4
    ```

=== "Fixes for the same release"

    Update the copy you have:

    ```sh
    cd /usr
    make src-update
    ```

=== "A new release"

    Switch the copy you have to the branch of the new release, replacing `X_Y`
    with its number:

    ```sh
    cd /usr/src
    git fetch origin
    git checkout DragonFly_RELEASE_X_Y
    git pull
    ```

    If git can't find the branch, your copy has only one. Move it away and
    download the new one as in the first tab:

    ```sh
    mv /usr/src /usr/src.old
    ```

### 3. Read the notes

`/usr/src/UPDATING` lists the changes that may need something from you, such as
removed drivers. Read the part about upgrading from your version:

```sh
less /usr/src/UPDATING
```

For a new release, also read its
[release notes](https://www.dragonflybsd.org/releases/).

### 4. Build

This changes nothing in the running system:

```sh
cd /usr/src
make build-all
```

Little appears on the screen, because the output goes to log files. The command
prints their names. If the build fails, look at the end of the last one.

If you use your own kernel configuration, add its name here and in the next step,
for example `make build-all KERNCONF=MYKERNEL`.

### 5. Install and reboot

Stop your databases and other services first. Then install the new kernel and
system, and reboot straight away:

```sh
cd /usr/src
make install-all && shutdown -r now
```

!!! warning "If you are connected over SSH"

    While the new system is being installed, and until the reboot, new SSH logins
    can fail. Don't close your session. Run the command inside `tmux`
    (`pkg install tmux`), so that it finishes and reboots even if you lose the
    connection.

### 6. Check the new system

After the reboot, check the version:

```sh
uname -r
```

Then check that the network and your services work. `service -e` lists the ones
that are enabled.

### 7. Update the rescue system

Do this only when the new system works. Until then, the rescue system from before
the upgrade is still there if you need it.

```sh
cd /usr/src
make initrd
```

If your disk is encrypted, don't skip this step: the same image unlocks it at
boot.

## What happens to your settings

| Files | In an upgrade |
|---|---|
| `rc.conf`, `fstab`, `sysctl.conf`, `pf.conf`, `login.conf`, `/boot/loader.conf`, users and passwords | Kept |
| `/etc/defaults`, `/etc/rc.d`, `/etc/periodic` | Replaced |
| `/etc/resolvconf.conf`, `/etc/dhcpcd.conf`, `/etc/devd.conf`, `/etc/rc.firewall` | Replaced, **even if you changed them** |

If you changed any of the files in the last row, copy them before you install,
and add your changes again afterwards.

The files that are kept don't get the improvements of the new release. To see
what is different, compare them with the new ones, for example:

```sh
diff -u /etc/login.conf /usr/src/etc/login.conf
```

## Upgrade the packages

After moving to a new release, reinstall all the packages, because each release
has its own set:

```sh
pkg update -f
pkg upgrade -f
```

Read the last plan that `pkg` shows
[before you accept it](../user-guide/install-software.md#keep-packages-up-to-date).
Then reboot, so that nothing keeps running from the old packages.

After fixes for the same release, a normal `pkg upgrade` is enough.

### Databases and Python programs

If your packages are from before November 2026, these need some extra steps.

#### PostgreSQL

The packages of other programs that use PostgreSQL now need version 18. If you
have an older server, `pkg` may remove it to make room. The data stays on the
disk, but version 18 can't read it, so save it **before** you upgrade the
packages:

```sh
pg_dumpall -U postgres > /root/pg-dumpall.sql
service postgresql stop
```

Don't use `pkg lock` to keep the old server: the upgrade then stops halfway.

After the upgrade, install version 18 and load the data:

```sh
pkg install postgresql18-server
service postgresql initdb
service postgresql start
psql -U postgres -f /root/pg-dumpall.sql postgres
```

#### MySQL

MySQL 8.0 stays on 8.0 and keeps its data. To be safe, save the data and stop the
server before you upgrade the packages:

```sh
mysqldump -u root -p --all-databases > /root/mysql-all.sql
service mysql-server stop
```

Start it again afterwards with `service mysql-server start`.

#### Python programs

The default Python is now 3.12. Programs installed as `py311-` packages are not
moved to it, and some stop working. List the ones you have:

```sh
pkg info -x '^py311-'
```

Install the new version of the programs you use, for example Certbot, and then
remove what is no longer needed:

```sh
pkg install py312-certbot
pkg autoremove
```

### Remove old libraries

The upgrade keeps some libraries that the new system no longer uses, in case your
packages still need them. When the packages are upgraded and everything works,
delete them:

```sh
cd /usr/src
make upgrade -DREMOVE_DEPRECATED
```

## If something goes wrong

### The new kernel does not boot

The previous kernel is kept in `/boot/kernel.old`. In the menu at the start,
press `o` for *Boot DragonFly using kernel.old*.

This helps when the kernel is the problem. The programs are still those of the
new version, so use it to repair the system and not to work with it for long.

If you install a second time, `kernel.old` is replaced as well. To keep a kernel
that you know works, copy it right after the first install. It then appears in
the menu under `b`:

```sh
cpdup /boot/kernel.old /boot/kernel.bak
```

### The system does not start at all

In the same menu, press `r` for *Boot DragonFly to a rescue ramdisk*. Use the
small letter: a capital `R` reboots. It starts a small system with basic tools,
which does not need your root filesystem to work.

You can also start from the [installation media](../user-guide/install.md) and
log in as `root`.

### pkg does not start

See [how to repair pkg](../user-guide/install-software.md#if-pkg-stops-working).

## Afterwards

A snapshot takes up more and more space as files change. When you are sure that
you don't need it, delete it:

```sh
hammer2 -s / pfs-delete before-upgrade
```
