# Lab 07 – Exploiting Ruby Deserialization Using a Documented Gadget Chain

**Difficulty:** Practitioner  
**Topic:** Insecure Deserialization  
**Goal:** Delete `/home/carlos/morale.txt` via RCE through Ruby `Marshal.load`

---

## Summary

The application stores its session state as a Ruby `Marshal`-serialized object, base64-encoded into the session cookie. There is no signing or encryption — the cookie is deserialized directly with `Marshal.load`. By replacing the session cookie with a crafted Marshal payload, arbitrary Ruby code executes on the server during deserialization.

---

## Vulnerability

**Root cause:** `Marshal.load` deserializes arbitrary Ruby objects without authentication. Any method defined on a deserialized object is callable, enabling gadget chains.

**Cookie format:**
```
session = Base64(Marshal.dump(user_object))
```

The raw cookie starts with `04 08` (Marshal version 4.8) — no HMAC, no encryption. Confirmed by decoding the wiener session cookie:
```
04 08 6f 3a 09 55 73 65 72 07  → object User with @username, @access_token
```

---

## Gadget Chain

**Source:** [devcraft.io — Universal deserialisation gadget for Ruby 2.x/3.x](https://devcraft.io/2021/01/07/universal-deserialisation-gadget-for-ruby-2-x-3-x.html) (vakzz, 2021)

**Works on:** Ruby 2.0 – 3.0.2 (patched in later rubygems)  
**Requirements:** Only Ruby standard library classes

**Chain execution path:**
```
Marshal.load
  → Gem::Requirement#marshal_load
    → Gem::Package::TarReader#each
      → Gem::Package::TarHeader.from(Net::BufferedIO)
        → Net::BufferedIO#read → LOG → @debug_output << msg
          → Net::WriteAdapter#<<  → @socket.__send__(@method_id, str)
            → Gem::RequestSet#resolve(@sets << @git_set)
              → Net::WriteAdapter#write → Kernel#system(@git_set)
```

**Key objects:**
| Variable | Class | Role |
|----------|-------|------|
| `wa1` | `Net::WriteAdapter` | Calls `Kernel#system` |
| `rs` | `Gem::RequestSet` | Holds command in `@git_set` |
| `wa2` | `Net::WriteAdapter` | Calls `rs.resolve` |
| `n` | `Net::BufferedIO` | Triggers `LOG` → `wa2` |
| `t` | `Gem::Package::TarReader` | Calls `TarHeader.from(n)` |
| `r` | `Gem::Requirement` | Entry point; `marshal_load` starts the chain |

---

## Exploitation

The base gadget chain payload (hex) runs `id`. To run a custom command, patch the `@git_set` string field in the Marshal bytes:

**Marshal string encoding** (`IVar` wrapping `String`):
```
49 22 <len+5> <command bytes> 06 3b 0c 54
```
where `len+5` is the Ruby Marshal small-integer encoding for the string length.

**Patch:**
- Old: `49 22 07 69 64 06 3b 0c 54` → `"id"` (len=2, byte=0x07)
- New: `49 22 1f <rm cmd bytes> 06 3b 0c 54` → `"rm /home/carlos/morale.txt"` (len=26, byte=0x1f)

The patched payload is base64-encoded and URL-encoded, then set as the `session` cookie. The first request returns HTTP 500 (deserialization triggers before the error handler), but the command executes.

---

## Why the Error Doesn't Matter

The chain triggers `Kernel#system(nil)` a second time (the `@sets << msg` write adapter path hits `nil` as argument), causing a `TypeError`. But by then `system("rm /home/carlos/morale.txt")` has already run. The lab marks itself solved upon the next request.

---

## Solve Script

```
python solve.py <LAB_URL>
```

The script:
1. Logs in as `wiener:peter` to confirm the cookie format
2. Patches the base gadget chain hex to embed the `rm` command
3. Base64+URL-encodes the payload
4. Sends it as the session cookie on a GET `/`
5. Checks the lab is solved
