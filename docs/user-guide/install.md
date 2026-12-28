---
status: new
---

# Installation

This guide installs DragonFly BSD on a whole disk with the text-mode installer
and the HAMMER2 filesystem.

The screenshots come from a 6.6 release candidate, installed in a virtual
machine. The 6.4 installer has the same screens.

## Before you start

You need:

- A 64-bit x86 (x86_64) machine, or a virtual machine.
- A disk that can be erased. 50 GB or more is best: below that, the installer
  warns that HAMMER2 filesystems can fill up quickly.
- A wired network connection. The installer has no screen for setting up
  Wi-Fi.
- For a physical machine, a USB flash drive of at least 2 GB.

Also find out whether the machine boots in **UEFI** or **legacy BIOS** mode,
because the installer asks. Most recent machines use UEFI. The firmware setup
screen usually shows it.

!!! danger "Back up your data"

    Installing on a whole disk erases everything on it, including other
    operating systems.

## Prepare the installation media

[Download an image](download.md), check it and uncompress it.

### Virtual machine

Attach the uncompressed ISO as a CD or DVD drive and start the machine from it.
Then go to [Boot the live system](#boot-the-live-system).

### USB flash drive

Write the uncompressed IMG to the whole flash drive. Find the device name first,
and check its size to be sure it is the right one.

!!! danger

    `dd` overwrites the device you give it without asking. With the wrong name
    you can lose the contents of another disk.

=== "DragonFly BSD, FreeBSD"

    As `root`, list the disks:

    ```sh
    camcontrol devlist
    ```

    Write the image, replacing `daX` with the flash drive:

    ```sh
    dd if=dfly-x86_64-{{ release }}_REL.img of=/dev/daX bs=1m
    ```

=== "Linux"

    List the disks:

    ```sh
    lsblk
    ```

    Write the image, replacing `sdX` with the flash drive:

    ```sh
    sudo dd if=dfly-x86_64-{{ release }}_REL.img of=/dev/sdX bs=1M conv=fsync status=progress
    ```

=== "macOS"

    List the disks:

    ```sh
    diskutil list external
    ```

    Unmount the flash drive and write the image, replacing `diskN` with the
    flash drive. Note the `r` in `rdiskN`, which makes it faster:

    ```sh
    diskutil unmountDisk /dev/diskN
    sudo dd if=dfly-x86_64-{{ release }}_REL.img of=/dev/rdiskN bs=1m
    ```

=== "Windows"

    Use a program that writes disk images, such as
    [Win32 Disk Imager](https://sourceforge.net/projects/win32diskimager/).

## Boot the live system

Start the machine from the installation media. You may have to choose it in the
firmware's boot menu.

A menu appears and boots DragonFly BSD after a few seconds. If a USB keyboard or
drive causes problems, choose *Boot DragonFly in Safe Mode* instead.

When the login prompt appears, type `installer` and press ++enter++. There is no
password.

![Login prompt of the live system](../assets/images/install/live-login.png)

To try the system or check your hardware first, log in as `root` instead, also
without a password. Nothing is written to your disks until you confirm it in the
installer.

## Install the system

These keys work in all the installer screens:

| Key | Action |
|---|---|
| ++tab++ or arrow keys | Move between buttons and fields |
| ++enter++ | Press the selected button |
| ++space++ | Tick or clear a checkbox |
| ++f1++ | Show help, where the screen offers it |
| ++f10++ | Redraw the screen |

### 1. Start the installation

Choose **Install DragonFly BSD**, and again on the next screen.

![Welcome screen of the installer](../assets/images/install/welcome.png)

### 2. Choose the boot mode

Choose **UEFI** or **Legacy BIOS**, whichever the machine uses. With the wrong
one, the installed system may not boot.

![UEFI or legacy BIOS question](../assets/images/install/boot-mode.png)

### 3. Select the disk

Choose the disk to install on. Check the size: the flash drive you started from
may also be in the list. Ignore the `vn` entries of 0MB, which are not real
disks.

![List of disks](../assets/images/install/select-disk.png)

The name depends on the type of disk:

| Name | Disk |
|---|---|
| `da0` | SATA (AHCI), SCSI or USB |
| `nvme0` | NVMe |
| `ad0` | IDE, or SATA in legacy mode |
| `vbd0` | VirtIO, in a virtual machine |

With legacy BIOS, the installer then asks how much of the disk to use. Choose
**Use Entire Disk**. With UEFI, it always uses the entire disk.

### 4. Confirm

This is the last chance to cancel. Check the disk once more: choosing **OK**
erases it. A message then confirms that the disk was formatted.

![Warning before the disk is erased](../assets/images/install/erase-disk.png)

### 5. Choose the filesystem

Choose **Use HAMMER2**, the recommended filesystem.

![Filesystem selection](../assets/images/install/file-system.png)

### 6. Create the partitions

The defaults suit most systems. To keep them, choose **Accept and Create**.

![Default partitions on a 100 GB disk](../assets/images/install/subpartitions.png)

| Partition | Default size | Contents |
|---|---|---|
| `/boot` | 1 GB | Kernel and boot files (UFS) |
| `swap` | Twice the memory, up to a tenth of the disk | Swap space |
| `/` | The largest part | The system, `/home` and installed software |
| `/build` | About a quarter of the disk | Files that usually need no backup: `/usr/obj`, `/var/crash`, `/var/cache`, `/var/spool`, `/var/log` and `/var/tmp` |

On small disks there is no separate `/build`, and those directories stay on `/`.

To encrypt a partition, tick **Encrypted** next to it. The installer then asks
for a passphrase, which you type with a US keyboard layout. `/boot` can't be
encrypted.

If any filesystem is smaller than 50 GB, a warning explains that you may have to
run `hammer2 bulkfree` to free space. Choose **OK** to continue.

### 7. Copy the files

Choose **Begin Installing Files** and wait. This takes a few minutes, depending
on the disk and the installation media.

### 8. Install the bootblocks

This step appears only with legacy BIOS. Keep the default values and choose
**Accept and Install Bootblocks**.

The system is now installed. Choose **Configure this System**.

![Installation finished](../assets/images/install/installed.png)

## Configure the system

Set at least the root password. The rest can also be changed later.

![Configuration menu](../assets/images/install/configure-menu.png)

- **Select timezone**: choose the region, then the city.
- **Set keyboard map**: only needed if your keyboard is not a US one. Do it
  before setting passwords, so that you type them with the right layout.
- **Set root password**: the password of the administrator account.
- **Add a user**: an account for everyday work. To let it become `root` with
  `su`, enter `wheel` in **Other Group Memberships**. Home Directory, User ID
  and Login Group can stay empty.

    ![Form to add a user](../assets/images/install/add-user.png)

- **Configure network interfaces**: choose your network card, not `lo0`, which
  is internal. Then choose **Use DHCP**, or **Configure Manually** to enter a
  fixed address, router and DNS server.

    ![Question about using DHCP](../assets/images/install/dhcp.png)

    The next screen shows the state of the interface. The address may still be
    missing, because it can take a few seconds to arrive.

- **Configure hostname and domain**: the name of the machine.

When you are done, choose **Return to Welcome Menu**, then **Reboot this
Computer**, and confirm with **Reboot**.

## First boot

Wait until the screen says that the operating system has halted. Remove the
installation media and press any key.

![The system has halted](../assets/images/install/halted.png)

With legacy BIOS, a small boot manager shows `F1 DF/FBSD`. It continues by
itself after a few seconds.

Log in at the prompt with the user you created, or as `root`.

![Login prompt of the installed system](../assets/images/install/first-boot.png)

To check the network, look for an `inet` address on your network card and test a
connection:

```sh
ifconfig
ping -c 3 www.dragonflybsd.org
```

### Remote access

The SSH server is enabled, but it accepts only keys, not passwords. To log in
from another machine, first add its public key to `~/.ssh/authorized_keys` of
your user.

## Next steps

- [Configure the system](config.md): Wi-Fi, users, automatic snapshots.
- [Install software](install-software.md) with `pkg`.
- Read the [handbook](https://www.dragonflybsd.org/docs/handbook/) (project
  wiki).
- To partition by hand or share the disk with another system, see
  [manual installation](https://www.dragonflybsd.org/docs/handbook/Installation/)
  (project wiki).
