# KTC Authentication (SSO)

ระบบ Login กลางของวิทยาลัย (Single Sign-On) สำหรับผู้ใช้ประมาณ 20,000 คน
ใช้ **Keycloak** ซึ่งเป็นระบบ Identity มาตรฐานแบบ open source (มาตรฐาน OpenID Connect / OAuth2)
รันทั้งหมดบน **Docker Compose** และเน้นความเสถียรเป็นอันดับแรก

```
               ผู้ใช้ / CMS / ระบบอื่น ๆ
                         │ HTTPS
                ┌────────▼────────┐
                │      nginx      │  TLS, จำกัด request, สลับไป node ที่ยังทำงานอยู่อัตโนมัติ
                └───┬─────────┬───┘
          ┌─────────▼──┐   ┌──▼─────────┐
          │ keycloak-1 │◄─►│ keycloak-2 │  2 node เป็น cluster เดียวกัน
          └─────────┬──┘   └──┬─────────┘  ถ้าตัวหนึ่งล่ม อีกตัวรับงานต่อ ผู้ใช้ไม่หลุด login
                ┌───▼─────────▼───┐
                │   PostgreSQL    │  เก็บผู้ใช้ รหัสผ่าน (hash) และ session
                └────────┬────────┘
                ┌────────▼────────┐
                │     backup      │  pg_dump อัตโนมัติทุกวัน เก็บย้อนหลัง 14 วัน
                └─────────────────┘
```

## ทำไมใช้ Keycloak แทนการเขียนระบบ login เอง

- เป็นระบบที่ใช้กันทั่วโลกและผ่านการทดสอบจากผู้ใช้จำนวนมากมาแล้ว รองรับคนหลักแสนคนได้สบาย 20,000 คนถือว่าเล็ก
- มีฟีเจอร์ความปลอดภัยครบ: hash รหัสผ่านด้วย Argon2, ล็อกบัญชีเมื่อกรอกรหัสผิดหลายครั้ง, บังคับเปลี่ยนรหัสครั้งแรก, รองรับ 2FA
- CMS และระบบอื่นของวิทยาลัย (LMS, ระบบทะเบียน, Wi-Fi ฯลฯ) ใช้ login เดียวกันได้ผ่าน OIDC
- มีหน้า Admin Console สำหรับจัดการผู้ใช้ ไม่ต้องเขียนเพิ่ม

## สเปกเครื่องที่แนะนำ

| | ขั้นต่ำ | แนะนำ |
|---|---|---|
| CPU | 4 vCPU | 8 vCPU |
| RAM | 8 GB | 16 GB |
| Disk | 40 GB SSD | 100 GB SSD |
| OS | Linux ที่ติดตั้ง Docker Engine 24+ และ Docker Compose v2 | |

ตัวที่ใช้แรงมากที่สุดคือ CPU สำหรับ hash รหัสผ่าน ผลทดสอบบนเครื่อง 4 vCPU อยู่ด้านล่าง

## ติดตั้งครั้งแรก

```bash
git clone <repo> ktc-auth && cd ktc-auth

# 1) สร้าง .env และสุ่มรหัสผ่าน/secret ทั้งหมด
cp .env.example .env
./scripts/gen-secrets.sh
nano .env            # แก้ AUTH_HOSTNAME, ADMIN_ALLOW_CIDR, CMS_ROOT_URL

# 2) ใส่ใบรับรอง TLS ของวิทยาลัย
#    nginx/certs/fullchain.pem และ nginx/certs/privkey.pem
#    (ถ้าแค่ทดสอบ ใช้ ./scripts/gen-selfsigned-cert.sh)

# 3) เปิดระบบ
docker compose up -d --build
./scripts/status.sh  # รอจนทุกตัวขึ้น (healthy) ใช้เวลาประมาณ 1–2 นาที
```

### สร้างผู้ดูแลระบบตัวจริง (ทำครั้งเดียว)

1. เปิด `https://<AUTH_HOSTNAME>/admin` จากเครื่องที่อยู่ในวง `ADMIN_ALLOW_CIDR`
2. login ด้วย `KC_BOOTSTRAP_ADMIN_USERNAME` / `KC_BOOTSTRAP_ADMIN_PASSWORD` จาก `.env`
3. ที่ realm **master** ให้สร้าง user ของผู้ดูแลระบบตัวจริง แล้ว assign role `admin` และเปิด 2FA (OTP) ด้วย
4. logout แล้ว login ใหม่ด้วยบัญชีตัวจริง จากนั้นลบ `temp-admin` ทิ้ง

> ผู้ใช้ทั่วไป (นักศึกษา อาจารย์ เจ้าหน้าที่) อยู่ใน realm **ktc** ส่วน realm **master** ใช้เฉพาะผู้ดูแลระบบ

## นำเข้าผู้ใช้จาก CSV

ไฟล์ CSV (UTF-8 ใส่ชื่อภาษาไทยได้):

```csv
username,first_name,last_name,email,group,password
660100001,สมชาย,ใจดี,,students,รหัสเริ่มต้น
t001,สมศรี,สอนดี,t001@ktc.ac.th,teachers,รหัสเริ่มต้น
```

- `group` คือ `students`, `teachers` หรือ `staff` ระบบจะใส่ role `student` / `teacher` / `staff` ให้อัตโนมัติ
- `email` ไม่บังคับ
- `password` คือรหัสเริ่มต้น ผู้ใช้จะถูกบังคับให้เปลี่ยนตอน login ครั้งแรก

```bash
python3 scripts/import-users.py users.csv \
  --url https://sso.ktc.ac.th --admin <admin> --password '<รหัส>'
```

นำเข้าได้ประมาณ 1,000 คนต่อ 45 วินาที (20,000 คนใช้เวลาราว 15 นาที)
user ที่มีอยู่แล้วจะถูกข้ามไป จึงรันซ้ำได้อย่างปลอดภัย

> ถ้าวิทยาลัยมี Active Directory / LDAP อยู่แล้ว เชื่อมต่อได้ที่ Admin Console → User federation
> โดยไม่ต้อง import ผู้ใช้และไม่ต้องเก็บรหัสผ่านซ้ำ

## เชื่อม CMS เข้ากับระบบ login (OpenID Connect)

ระบบสร้าง client ชื่อ `cms` ไว้ให้แล้ว ค่าที่ต้องใส่ใน CMS มีดังนี้

| ค่า | |
|---|---|
| Issuer / Discovery | `https://<AUTH_HOSTNAME>/realms/ktc` (`/.well-known/openid-configuration`) |
| Client ID | `cms` |
| Client Secret | ค่า `CMS_CLIENT_SECRET` ใน `.env` |
| Redirect URI | ต้องขึ้นต้นด้วย `CMS_ROOT_URL/` |
| Flow | Authorization Code + PKCE (S256) |

ข้อมูลใน token ที่ CMS นำไปใช้ได้: `preferred_username`, `name`, `email`, `roles` (เช่น `["student"]`) และ `groups` (เช่น `["students"]`)
แนะนำให้ใช้ library OIDC มาตรฐานของภาษาที่ CMS ใช้ (เช่น `openid-client` สำหรับ Node, `Authlib` สำหรับ Python, `laravel/socialite` + Keycloak provider สำหรับ PHP)

## งานประจำวัน

| ต้องการ | คำสั่ง |
|---|---|
| ดูสถานะ | `./scripts/status.sh` |
| ดู log | `docker compose logs -f --tail=100 keycloak-1` |
| restart เฉพาะ Keycloak (ไม่มี downtime) | `docker compose restart keycloak-2` แล้วตามด้วย `keycloak-1` |
| สำรองข้อมูลทันที | `./scripts/backup-now.sh` |
| กู้ข้อมูลจาก backup | `./scripts/restore.sh backups/keycloak-YYYYMMDD-HHMMSS.dump` |
| ปิดทั้งระบบ | `docker compose down` (ข้อมูลยังอยู่ ห้ามใส่ `-v` เพราะจะลบฐานข้อมูล) |

**Backup**: container `backup` จะ dump ฐานข้อมูลทุกวัน (`BACKUP_INTERVAL_SECONDS`) ไว้ที่ `./backups`
และลบไฟล์ที่เก่ากว่า `BACKUP_KEEP_DAYS` วัน
**ควร copy โฟลเดอร์ `backups/` ไปเก็บไว้นอกเครื่องด้วย** เช่น NAS หรือ cloud storage เพราะถ้า disk เสีย backup ในเครื่องเดียวกันก็จะหายไปด้วย

**อัปเกรด Keycloak**: รัน `./scripts/backup-now.sh` ก่อน → แก้เลขเวอร์ชันใน `keycloak/Dockerfile` และ `docker-compose.yml`
→ `docker compose up -d --build` ควรทดสอบบนเครื่องทดสอบก่อนเสมอ

## อาการผิดปกติและวิธีแก้

| อาการ | สาเหตุที่เป็นไปได้ / วิธีแก้ |
|---|---|
| เปิดหน้า login ได้ 502/504 | ดู `./scripts/status.sh` ถ้า keycloak ทั้ง 2 ตัวไม่ healthy ให้ดู `docker compose logs keycloak-1` ส่วนใหญ่เป็นเพราะต่อฐานข้อมูลไม่ได้ |
| ได้ 503 หลังเพิ่งเปิดเครื่อง | Keycloak กำลังเริ่มระบบ รอ 1–2 นาที (keycloak-2 จะรอให้ keycloak-1 พร้อมก่อน ซึ่งเป็นการทำงานปกติ) |
| ผู้ใช้แจ้งว่า "บัญชีถูกล็อก" | กรอกรหัสผิด 5 ครั้ง ระบบจะปลดล็อกเองใน 1–15 นาที หรือปลดเองได้ที่ Admin Console → Users → เลือก user |
| ผู้ใช้ลืมรหัสผ่าน | Admin Console → Users → Credentials → Reset password (ติ๊ก Temporary) หรือตั้งค่า SMTP แล้วเปิด "Forgot password" |
| ผู้ใช้หลายคนได้ 429 | จำกัด request ต่อ IP ทำงาน ถ้าทุกคนออกเน็ตผ่าน IP เดียวกัน ให้เพิ่ม `LOGIN_RATE_PER_IP` ใน `.env` แล้วรัน `docker compose up -d nginx` |
| container ตัวหนึ่งล่มซ้ำ ๆ | ดู log ของตัวนั้น ถ้าเป็น OutOfMemory ให้เพิ่ม `KC_MEMORY_LIMIT` |
| ระบบเสียหนักจนแก้ไม่ได้ | `docker compose down` → `docker compose up -d` (ข้อมูลอยู่ใน volume จึงไม่หาย) ถ้าข้อมูลเสียให้ใช้ `restore.sh` |

## สิ่งที่ออกแบบไว้เพื่อความเสถียร

- **Keycloak 2 node** ถ้าตัวหนึ่งล่ม nginx จะส่งงานไปอีกตัวทันที และ session อยู่ทั้งใน cluster และในฐานข้อมูล ผู้ใช้จึงไม่หลุด login แม้ restart ทั้งระบบ
- **IP คงที่ (172.30.0.11/.12)** nginx จะไม่ชี้ไป IP เก่าหลัง container ถูกสร้างใหม่
  (ถ้า subnet `172.30.0.0/24` ชนกับวงแลนของวิทยาลัย ให้แก้ใน `docker-compose.yml` และ `nginx/templates/auth.conf.template`)
- **ป้องกัน split-brain หลังไฟดับ** keycloak-2 จะรอให้ keycloak-1 พร้อมก่อน (ไม่เกิน 90 วินาที) แล้วจึง join cluster เดียวกัน
- **ปิด mTLS ของ cluster** ถ้าเปิดไว้และทั้ง 2 node เริ่มพร้อมกัน แต่ละตัวจะสร้าง certificate ของตัวเอง แล้วรวม cluster กลับไม่ได้อีก
  ส่วนการสื่อสารภายใน cluster (พอร์ต 7800) อยู่ใน Docker network ภายในที่ไม่ได้เปิดออกภายนอก
- **healthcheck ทุกตัว** และตั้ง `restart: unless-stopped` ทำให้ Docker restart container ที่ล่มให้เอง
- **ระบายโหลดเกิน** ถ้าคิวยาวเกิน 1,000 request Keycloak จะตอบ 503 ทันที แทนที่จะค้างจนล่ม
- **จำกัดขนาด log** (50MB × 5 ไฟล์ต่อ container) ป้องกัน disk เต็ม
- **จำกัด RAM ต่อ container** ถ้าตัวใดตัวหนึ่งกิน RAM ผิดปกติ จะไม่ลากทั้งเครื่องล่ม

## ผลการทดสอบ (เครื่อง 4 vCPU / 16 GB ที่รันตัวยิงโหลดอยู่บนเครื่องเดียวกันด้วย)

| การทดสอบ | ผล |
|---|---|
| login ปกติ 1,000 คน พร้อมกัน 100 | สำเร็จ 1,000/1,000, **25.6 login/วินาที**, p95 4.1 วินาที |
| login ครั้งแรก + เปลี่ยนรหัส 1,000 คน พร้อมกัน 100 | สำเร็จ 1,000/1,000, 12.6 คน/วินาที |
| ทุก request มาจาก IP เดียว (จำลอง NAT ของวิทยาลัย) | ไม่โดน 429 |
| kill keycloak-1 หรือ keycloak-2 ขณะใช้งาน | ผู้ใช้ยัง login อยู่ ใช้งานต่อได้ภายใน 0–4 วินาที |
| restart ทั้งระบบรวมฐานข้อมูล | session ยังอยู่ ผู้ใช้ไม่ต้อง login ใหม่ |
| จำลองไฟดับ (kill ทั้ง 2 node แล้วเริ่มพร้อมกัน) | cluster กลับมาเป็น 2 node ได้เอง ไม่เกิด split-brain |
| backup → แก้ข้อมูล → restore | ข้อมูลกลับมาตรงกับตอน backup |
| ติดตั้งใหม่จาก volume ว่าง | realm, client และ user profile ถูก import ครบ |

ถ้าคิดแบบหยาบ ๆ ผู้ใช้ 20,000 คน login ภายใน 15 นาทีเท่ากับประมาณ 22 login/วินาที ซึ่งเครื่อง 4 vCPU ยังรับไหว
**แนะนำเครื่อง 8 vCPU เพื่อเผื่อช่วงที่คนเข้าพร้อมกันมาก ๆ** เช่น วันลงทะเบียนหรือวันประกาศผล

## โครงสร้างไฟล์

```
docker-compose.yml          ทุก service รวมถึง healthcheck, ขีดจำกัด RAM และ IP คงที่
.env.example                ค่าตั้งต้นทั้งหมด (copy เป็น .env)
keycloak/Dockerfile         image Keycloak แบบ optimized
keycloak/start-after-peer.sh  ตัวเริ่มของ keycloak-2 (รอ keycloak-1 ก่อน)
keycloak/realm/ktc-realm.json  ค่าของ realm ktc: นโยบายรหัสผ่าน, การล็อกบัญชี, role, group, client cms
nginx/                      reverse proxy, TLS, rate limit
backup/backup.sh            backup อัตโนมัติ
scripts/                    status, backup-now, restore, import-users, gen-secrets, gen-selfsigned-cert
```

> `ktc-realm.json` ถูก import **ครั้งแรกครั้งเดียว** ถ้าจะแก้ค่าหลังจากนั้นให้แก้ผ่าน Admin Console
