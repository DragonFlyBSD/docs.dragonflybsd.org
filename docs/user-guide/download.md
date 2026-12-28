# Obtaining DragonFly BSD

Where to get the installation images, the development snapshots and the source
code.

## Versions available

DragonFly BSD has two versions available:

- **RELEASE**: The recommended version for most users. It is meant to be
stable and receives fixes when needed, i.e. patches for security, stability
and sometimes, although less often, features.

- **Bleeding-edge**: Snapshots of the ongoing development. At times they are
less stable and can crash more often. This version is recommended for
developers.

DragonFly BSD runs on 64-bit x86 (x86_64) machines only.

## Choosing an image

- **IMG**: write it to a USB flash drive. This is the usual choice for a
physical machine.
- **ISO**: burn it to a DVD or attach it to a virtual machine.

Both are live systems: they boot without touching your disks. Log in as `root`
(no password) to try DragonFly BSD on your hardware, or as `installer` to start
the installer.

## Official downloads

### RELEASE

[RELEASE {{ release }} IMG (bz2) :fontawesome-solid-download:](https://avalon.dragonflybsd.org/iso-images/dfly-x86_64-{{ release }}_REL.img.bz2){ .md-button .md-button--primary } [RELEASE {{ release }} ISO (bz2) :fontawesome-solid-download:](https://avalon.dragonflybsd.org/iso-images/dfly-x86_64-{{ release }}_REL.iso.bz2){ .md-button .md-button--primary }

Uncompressed images and older releases are in the
[release directory](https://avalon.dragonflybsd.org/iso-images/). See also the
[release notes](https://www.dragonflybsd.org/releases/).

### Bleeding-edge

[BLEEDING-EDGE IMG (bz2) :fontawesome-solid-download:](https://avalon.dragonflybsd.org/snapshots/x86_64/DragonFly-x86_64-LATEST-IMG.img.bz2){ .md-button .md-button--primary } [BLEEDING-EDGE ISO (bz2) :fontawesome-solid-download:](https://avalon.dragonflybsd.org/snapshots/x86_64/DragonFly-x86_64-LATEST-ISO.iso.bz2){ .md-button .md-button--primary }

## Checking the download

Compute the MD5 checksum of the file you downloaded:

=== "DragonFly BSD, FreeBSD, macOS"

    ```sh
    md5 dfly-x86_64-{{ release }}_REL.img.bz2
    ```

=== "Linux"

    ```sh
    md5sum dfly-x86_64-{{ release }}_REL.img.bz2
    ```

Compare the result with the line for that file in
[md5.txt](https://avalon.dragonflybsd.org/iso-images/md5.txt). If they differ,
download the file again. There are no published checksums for the bleeding-edge
images.

Then uncompress the image:

```sh
bunzip2 dfly-x86_64-{{ release }}_REL.img.bz2
```

The [installation guide](install.md) explains what to do with it.

## Mirrors

A mirror close to you may be faster. Depending on the mirror, it may carry:

- DPorts binary packages.
- Release ISOs and images.
- Snapshot ISOs, images and kernels.
- Git source code repositories.

See the [complete list of mirrors](https://www.dragonflybsd.org/mirrors/).

## Getting the source code

### Base and kernel

DragonFly BSD uses git and hosts its own main repository:

```sh
git clone git://crater.dragonflybsd.org/dragonfly.git
```

The same repository is available from the main mirror:

```sh
git clone git://avalon.dragonflybsd.org/dragonfly.git
```

And from [GitHub](https://github.com/DragonFlyBSD/DragonFlyBSD):

```sh
git clone https://github.com/DragonFlyBSD/DragonFlyBSD.git
```

### DPorts and DeltaPorts

The main repositories for [DPorts](https://github.com/DragonFlyBSD/DPorts) and
[DeltaPorts](https://github.com/DragonFlyBSD/DeltaPorts) are hosted on GitHub:

```sh
git clone https://github.com/DragonFlyBSD/DPorts.git
git clone https://github.com/DragonFlyBSD/DeltaPorts.git
```
