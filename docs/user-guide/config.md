---
status: new
---

# Configuration

How to set up a system you have just [installed](install.md): network, users,
clock, language and automatic snapshots.

Run the commands on this page as `root`. Where the 6.4 and 6.6 releases differ,
choose yours in the tabs.

## How settings work

Most settings are in a few text files:

| File | Contents |
|---|---|
| `/etc/rc.conf` | Services, network, host name, keyboard |
| `/etc/sysctl.conf` | Kernel settings, applied at boot |
| `/boot/loader.conf` | Settings and modules loaded before the kernel starts |
| `/etc/periodic.conf` | Nightly, weekly and monthly maintenance |

The defaults for `rc.conf` and `periodic.conf` are in `/etc/defaults`. Don't edit
those files, because an upgrade replaces them. They are a good place to look up
what you can set. To change something, put the line in the file in `/etc`, which
takes precedence.

Lines in `rc.conf` have the form `name="value"`, without spaces around the `=`.
After editing it, check it for mistakes:

```sh
sh -n /etc/rc.conf
```

No output means that the syntax is correct.

A change in `rc.conf` takes effect at the next boot, or when you restart the
service it belongs to. To turn services on and off, use `rcenable` and
`rcdisable`, which [edit the file for you](install-software.md#start-a-service).

## Wired network

If you chose DHCP in the installer, the network already works and you can skip
this section.

Find the name of your network card. It is the one that is not `lo0`, for example
`em0`:

```sh
ifconfig
```

!!! warning "If you are connected over SSH"

    Restarting the network can cut your connection. Make these changes at the
    machine itself, or have another way to reach it.

### Automatic address (DHCP)

=== "6.4"

    Set it for each network card:

    ``` { .sh title="/etc/rc.conf" }
    ifconfig_em0="DHCP"
    ```

    Then restart the network:

    ```sh
    rcrestart netif
    ```

=== "6.6"

    One setting covers all the network cards, for IPv4 and IPv6. First delete any
    `ifconfig_em0="DHCP"` line from `/etc/rc.conf`; the installer adds one. Then
    enable the DHCP client:

    ```sh
    rcenable dhcpcd
    ```

    Setting `ifconfig_em0="DHCP"` for each card, as in 6.4, still works.

### Fixed address

Use the addresses of your own network in place of these:

``` { .sh title="/etc/rc.conf" }
ifconfig_em0="inet 192.168.1.10 netmask 255.255.255.0"
defaultrouter="192.168.1.1"
```

``` { .text title="/etc/resolv.conf" }
nameserver 192.168.1.1
```

Then restart the network:

```sh
rcrestart netif
rcrestart routing
```

### Use other DNS servers with DHCP

`/etc/resolv.conf` is written automatically when you use DHCP, so changes to it
are lost. Name your servers here instead, and they are used before the ones from
DHCP:

``` { .sh title="/etc/resolvconf.conf" }
name_servers="192.168.1.53"
```

Apply the change:

```sh
resolvconf -u
```

An upgrade of the system replaces this file, so add the line again afterwards.

### Host name

Set it in `rc.conf`:

``` { .sh title="/etc/rc.conf" }
hostname="myhost.example.org"
```

To change it now as well, without rebooting:

```sh
hostname myhost.example.org
```

## Wi-Fi

1. Find your wireless card, for example `iwm0`:

    ```sh
    sysctl net.wlan.devices
    ```

    If the list is empty, DragonFly BSD has no driver loaded for the card.

2. Save the name and password of your network. The command waits for you to type
   the password and press ++enter++:

    ```sh
    wpa_passphrase "MyNetwork" >> /etc/wpa_supplicant.conf
    ```

3. The file now contains a password, so let only `root` read it:

    ```sh
    chmod 600 /etc/wpa_supplicant.conf
    ```

4. Create the wireless interface, `wlan0`, from your card, and connect with DHCP:

    ``` { .sh title="/etc/rc.conf" }
    wlans_iwm0="wlan0"
    ifconfig_wlan0="WPA DHCP"
    ```

5. Start it:

    ```sh
    rcrestart netif
    ```

To check the connection, look for `status: associated` and an `inet` address:

```sh
ifconfig wlan0
```

To see the networks in range:

```sh
ifconfig wlan0 list scan
```

To add another network, repeat steps 2 and 5.

## Users

### Add a user

```sh
adduser
```

It asks one question at a time. ++enter++ accepts the value in brackets.

When it asks whether to invite the user into other groups, enter `wheel` if they
should be able to become `root` with `su`. For a user that already exists:

```sh
pw groupmod wheel -m alice
```

It takes effect the next time they log in.

### Change or remove a user

| Command | Action |
|---|---|
| `passwd alice` | Set a new password |
| `chsh -s /usr/local/bin/bash alice` | Change the shell |
| `rmuser alice` | Remove the user, and their files if you agree |

### Run single commands as root

To run a command as `root` without logging in as `root`, install `sudo` or the
simpler `doas`:

=== "sudo"

    ```sh
    pkg install sudo
    visudo
    ```

    In the editor, remove the `#` from the line that begins with
    `# %wheel ALL=(ALL:ALL) ALL`.

=== "doas"

    ```sh
    pkg install doas
    ```

    ``` { .text title="/usr/local/etc/doas.conf" }
    permit :wheel
    ```

Members of `wheel` can then run, for example, `sudo pkg upgrade` or
`doas pkg upgrade`, with their own password.

## Date and time

To change the time zone:

```sh
tzsetup
```

On a physical machine, it first asks whether the machine's clock is set to UTC.
Answer no if you share the machine with Windows, or if you are not sure.

To keep the clock accurate over the network:

=== "6.4"

    Enable the time service:

    ```sh
    rcenable dntpd
    ```

=== "6.6"

    The time service, `dntpd`, is already enabled. To check that it is running:

    ```sh
    rcstatus dntpd
    ```

## Keyboard and language

To choose the keyboard layout of the console from a list:

```sh
kbdmap
```

The change lasts until you reboot. To keep it, copy the line that the command
prints into `rc.conf`. For example, for a Spanish keyboard:

``` { .sh title="/etc/rc.conf" }
keymap="spanish.iso.kbd"
```

The language is set for each user, in a file in their home directory. To see the
available ones, run `locale -a`. For example, for Spanish:

``` { .text title="~/.login_conf" }
me:charset=UTF-8:lang=es_ES.UTF-8:
```

As that user, compile the file, then log out and in again:

```sh
cap_mkdb ~/.login_conf
```

## HAMMER2 snapshots

A snapshot keeps the state of a filesystem at one moment, so you can get back a
file that you deleted or changed later. Creating one is immediate and takes no
space at first. Space is needed only as files change or are deleted, because the
snapshot keeps the old contents.

!!! warning "Snapshots are not backups"

    They are on the same disk. If it fails, they are lost too.

### Automatic snapshots

They are off by default. To turn them on:

``` { .sh title="/etc/periodic.conf" }
daily_snapshot_hammer2_enable="YES"
weekly_snapshot_hammer2_enable="YES"
```

The daily snapshot is taken shortly after 3:00, if the machine is on. The system
keeps about 15 daily and 6 weekly ones, or more if there is plenty of space, and
deletes the oldest. It takes none while the filesystem is more than 90% full.

This includes all the mounted HAMMER2 filesystems. To leave out `/build`, which
has nothing that needs to be kept, name only the ones you want:

``` { .sh title="/etc/periodic.conf" }
daily_snapshot_hammer2_dirs="/"
weekly_snapshot_hammer2_dirs="/"
```

### Take a snapshot yourself

For example, before a large upgrade:

```sh
hammer2 snapshot / before-upgrade
```

It does not include `/boot`, which is a separate filesystem.

### Get a file back

1. List the snapshots. They appear together with the filesystem itself, usually
   called `ROOT`:

    ```sh
    hammer2 -s / pfs-list
    ```

2. Mount the one you want, by its name after an `@`:

    ```sh
    mount_hammer2 @before-upgrade /mnt
    ```

3. Copy the file:

    ```sh
    cp -p /mnt/home/alice/notes.txt /home/alice/
    ```

4. Unmount the snapshot:

    ```sh
    umount /mnt
    ```

### Delete a snapshot

Check the name carefully: the same command also deletes filesystems.

```sh
hammer2 -s / pfs-delete before-upgrade
```

The space is freed by the cleanup that runs every night.

## More information

- [Install software](install-software.md) with `pkg`.
- [Upgrade the system](../extras/upgrade.md).
- Manual pages:
  [rc.conf](https://man.dragonflybsd.org/?command=rc.conf&section=5),
  [periodic.conf](https://man.dragonflybsd.org/?command=periodic.conf&section=5),
  [ifconfig](https://man.dragonflybsd.org/?command=ifconfig&section=8) and
  [hammer2](https://man.dragonflybsd.org/?command=hammer2&section=8).
