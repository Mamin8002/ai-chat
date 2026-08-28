import asyncio
import json
import os
import time
import httpx
import aiofiles
import aiosqlite
import requests
from quart import Quart, render_template, websocket, request, jsonify, send_file, abort, make_response, \
    send_from_directory
from fusionbrain_sdk_python import AsyncFBClient, PipelineType

asyncio.set_event_loop_policy(asyncio.WindowsSelectorEventLoopPolicy())

conn = None
app = Quart(__name__, template_folder='.')
IMAGE_FOLDER = os.path.join(os.path.dirname(__file__), 'image')
async_client = AsyncFBClient(x_key="12E83F824978DE5205C6626E55017571", x_secret="83834F3E88DA2535A43AEED1235CEBFF")

adfgg = """\u0418\u0441\u043f\u043e\u043b\u044c\u0437\u043e\u0432\u0430\u043d\u0438\u0435 \u0444\u0430\u0439\u043b\u043e\u0432 cookie \u0434\u043b\u044f \u0438\u0434\u0435\u043d\u0442\u0438\u0444\u0438\u043a\u0430\u0446\u0438\u0438 \u043f\u043e\u043b\u044c\u0437\u043e\u0432\u0430\u0442\u0435\u043b\u0435\u0439 \u043d\u0430 \u0441\u0430\u0439\u0442\u0435 \u2014 \u044d\u0442\u043e \u0440\u0430\u0441\u043f\u0440\u043e\u0441\u0442\u0440\u0430\u043d\u0451\u043d\u043d\u044b\u0439 \u043f\u043e\u0434\u0445\u043e\u0434. \u0412\u043e\u0442 \u043f\u043e\u0448\u0430\u0433\u043e\u0432\u043e\u0435 \u0440\u0443\u043a\u043e\u0432\u043e\u0434\u0441\u0442\u0432\u043e:\n\n---\n\n### **1. \u0427\u0442\u043e \u0442\u0430\u043a\u043e\u0435 cookies?**\nCookies \u2014 \u044d\u0442\u043e \u043d\u0435\u0431\u043e\u043b\u044c\u0448\u0438\u0435 \u0442\u0435\u043a\u0441\u0442\u043e\u0432\u044b\u0435 \u0444\u0430\u0439\u043b\u044b, \u0445\u0440\u0430\u043d\u044f\u0449\u0438\u0435\u0441\u044f \u0432 \u0431\u0440\u0430\u0443\u0437\u0435\u0440\u0435 \u043f\u043e\u043b\u044c\u0437\u043e\u0432\u0430\u0442\u0435\u043b\u044f. \u041e\u043d\u0438 \u043c\u043e\u0433\u0443\u0442 \u0441\u043e\u0434\u0435\u0440\u0436\u0430\u0442\u044c \u0443\u043d\u0438\u043a\u0430\u043b\u044c\u043d\u044b\u0435 \u0438\u0434\u0435\u043d\u0442\u0438\u0444\u0438\u043a\u0430\u0442\u043e\u0440\u044b, \u043f\u0440\u0435\u0434\u043f\u043e\u0447\u0442\u0435\u043d\u0438\u044f \u0438\u043b\u0438 \u0434\u0440\u0443\u0433\u0443\u044e \u0438\u043d\u0444\u043e\u0440\u043c\u0430\u0446\u0438\u044e, \u043a\u043e\u0442\u043e\u0440\u0443\u044e \u0441\u0435\u0440\u0432\u0435\u0440 \u043c\u043e\u0436\u0435\u0442 \u0438\u0441\u043f\u043e\u043b\u044c\u0437\u043e\u0432\u0430\u0442\u044c \u0434\u043b\u044f \u0438\u0434\u0435\u043d\u0442\u0438\u0444\u0438\u043a\u0430\u0446\u0438\u0438 \u043f\u043e\u043b\u044c\u0437\u043e\u0432\u0430\u0442\u0435\u043b\u044f.\n\n---\n\n### **2. \u0423\u0441\u0442\u0430\u043d\u043e\u0432\u043a\u0430 cookies**\n\n#### \u0427\u0435\u0440\u0435\u0437 HTTP-\u0437\u0430\u0433\u043e\u043b\u043e\u0432\u043a\u0438 (\u0441\u0435\u0440\u0432\u0435\u0440)\n\u0421\u0435\u0440\u0432\u0435\u0440 \u043c\u043e\u0436\u0435\u0442 \u0443\u0441\u0442\u0430\u043d\u043e\u0432\u0438\u0442\u044c cookie, \u0434\u043e\u0431\u0430\u0432\u0438\u0432 HTTP-\u0437\u0430\u0433\u043e\u043b\u043e\u0432\u043e\u043a `Set-Cookie` \u0432 \u043e\u0442\u0432\u0435\u0442:\n\n```\nSet-Cookie: user_id=12345; Path=/; HttpOnly; Secure; SameSite=Strict\n```\n\n#### \u0427\u0435\u0440\u0435\u0437 JavaScript (\u043a\u043b\u0438\u0435\u043d\u0442)\n```javascript\ndocument.cookie = \"user_id=12345; path=/; max-age=3600; Secure; SameSite=Strict\";\n```\n\n- **`user_id=12345`** \u2014 \u043a\u043b\u044e\u0447 \u0438 \u0437\u043d\u0430\u0447\u0435\u043d\u0438\u0435.\n- **`path=/`** \u2014 \u0434\u043e\u0441\u0442\u0443\u043f\u043d\u043e \u043d\u0430 \u0432\u0441\u0451\u043c \u0441\u0430\u0439\u0442\u0435.\n- **`max-age=3600`** \u2014 \u0441\u0440\u043e\u043a \u0436\u0438\u0437\u043d\u0438 (3600 \u0441\u0435\u043a\u0443\u043d\u0434).\n- **`Secure`** \u2014 \u043e\u0442\u043f\u0440\u0430\u0432\u043b\u044f\u0442\u044c \u0442\u043e\u043b\u044c\u043a\u043e \u043f\u043e HTTPS.\n- **`SameSite=Strict`** \u2014 \u043f\u0440\u0435\u0434\u043e\u0442\u0432\u0440\u0430\u0449\u0430\u0435\u0442 \u043f\u0435\u0440\u0435\u0434\u0430\u0447\u0443 cookie \u043d\u0430 \u0434\u0440\u0443\u0433\u0438\u0435 \u0441\u0430\u0439\u0442\u044b.\n\n---\n\n### **3. \u0427\u0442\u0435\u043d\u0438\u0435 cookies**\n\n#### \u0427\u0435\u0440\u0435\u0437 JavaScript\n```javascript\nfunction getCookie(name) {\n    const cookies = document.cookie.split('; ');\n    for (let cookie of cookies) {\n        const [key, value] = cookie.split('=');\n        if (key === name) return value;\n    }\n    return null;\n}\n\n// \u041f\u0440\u0438\u043c\u0435\u0440 \u0438\u0441\u043f\u043e\u043b\u044c\u0437\u043e\u0432\u0430\u043d\u0438\u044f\nconst userId = getCookie('user_id');\nconsole.log(userId); // 12345 (\u0435\u0441\u043b\u0438 cookie \u0441\u0443\u0449\u0435\u0441\u0442\u0432\u0443\u0435\u0442)\n```\n\n#### \u0427\u0435\u0440\u0435\u0437 \u0441\u0435\u0440\u0432\u0435\u0440\n\u041d\u0430 \u0441\u0435\u0440\u0432\u0435\u0440\u0435 cookie \u0430\u0432\u0442\u043e\u043c\u0430\u0442\u0438\u0447\u0435\u0441\u043a\u0438 \u043e\u0442\u043f\u0440\u0430\u0432\u043b\u044f\u044e\u0442\u0441\u044f \u0432 \u0437\u0430\u043f\u0440\u043e\u0441\u0435 \u0437\u0430\u0433\u043e\u043b\u043e\u0432\u043a\u0430 `Cookie`:\n\n```\nCookie: user_id=12345\n```\n\n\u0421\u0435\u0440\u0432\u0435\u0440 \u043c\u043e\u0436\u0435\u0442 \u043e\u0431\u0440\u0430\u0431\u043e\u0442\u0430\u0442\u044c \u044d\u0442\u043e \u0437\u043d\u0430\u0447\u0435\u043d\u0438\u0435 \u0434\u043b\u044f \u0438\u0434\u0435\u043d\u0442\u0438\u0444\u0438\u043a\u0430\u0446\u0438\u0438 \u043f\u043e\u043b\u044c\u0437\u043e\u0432\u0430\u0442\u0435\u043b\u044f.\n\n---\n\n### **4. \u0418\u0434\u0435\u043d\u0442\u0438\u0444\u0438\u043a\u0430\u0446\u0438\u044f \u043f\u043e\u043b\u044c\u0437\u043e\u0432\u0430\u0442\u0435\u043b\u044f**\n\n1. **\u0421\u043e\u0437\u0434\u0430\u043d\u0438\u0435 \u0443\u043d\u0438\u043a\u0430\u043b\u044c\u043d\u043e\u0433\u043e \u0438\u0434\u0435\u043d\u0442\u0438\u0444\u0438\u043a\u0430\u0442\u043e\u0440\u0430**  \n   \u041f\u0440\u0438 \u043f\u0435\u0440\u0432\u043e\u043c \u0432\u0438\u0437\u0438\u0442\u0435 \u043f\u043e\u043b\u044c\u0437\u043e\u0432\u0430\u0442\u0435\u043b\u044f \u0441\u0435\u0440\u0432\u0435\u0440 \u0441\u043e\u0437\u0434\u0430\u0451\u0442 \u0443\u043d\u0438\u043a\u0430\u043b\u044c\u043d\u044b\u0439 ID (\u043d\u0430\u043f\u0440\u0438\u043c\u0435\u0440, UUID) \u0438 \u043e\u0442\u043f\u0440\u0430\u0432\u043b\u044f\u0435\u0442 \u0435\u0433\u043e \u0432 cookie.\n\n2. **\u0421\u043e\u0445\u0440\u0430\u043d\u0435\u043d\u0438\u0435 \u0434\u0430\u043d\u043d\u044b\u0445 \u043d\u0430 \u0441\u0435\u0440\u0432\u0435\u0440\u0435**  \n   \u0421\u0435\u0440\u0432\u0435\u0440 \u0441\u0432\u044f\u0437\u044b\u0432\u0430\u0435\u0442 \u044d\u0442\u043e\u0442 ID \u0441 \u0438\u043d\u0444\u043e\u0440\u043c\u0430\u0446\u0438\u0435\u0439 \u043e \u043f\u043e\u043b\u044c\u0437\u043e\u0432\u0430\u0442\u0435\u043b\u0435 \u0432 \u0431\u0430\u0437\u0435 \u0434\u0430\u043d\u043d\u044b\u0445.\n\n3. **\u041f\u0440\u043e\u0432\u0435\u0440\u043a\u0430 \u043f\u0440\u0438 \u043a\u0430\u0436\u0434\u043e\u043c \u0437\u0430\u043f\u0440\u043e\u0441\u0435**  \n   \u0411\u0440\u0430\u0443\u0437\u0435\u0440 \u043e\u0442\u043f\u0440\u0430\u0432\u043b\u044f\u0435\u0442 cookie \u0441 \u0437\u0430\u043f\u0440\u043e\u0441\u043e\u043c. \u0421\u0435\u0440\u0432\u0435\u0440 \u0441\u0447\u0438\u0442\u044b\u0432\u0430\u0435\u0442 `user_id` \u0438\u0437 cookie, \u0438\u0449\u0435\u0442 \u0435\u0433\u043e \u0432 \u0431\u0430\u0437\u0435 \u0434\u0430\u043d\u043d\u044b\u0445 \u0438 \u0438\u0434\u0435\u043d\u0442\u0438\u0444\u0438\u0446\u0438\u0440\u0443\u0435\u0442 \u043f\u043e\u043b\u044c\u0437\u043e\u0432\u0430\u0442\u0435\u043b\u044f.\n\n---\n\n### **5. \u041f\u0440\u0438\u043c\u0435\u0440: \u0421\u0435\u0440\u0432\u0435\u0440 \u043d\u0430 Python (Quart)**\n\n```python\nfrom quart import Quart, request, make_response\n\napp = Quart(__name__)\n\n@app.route('/')\nasync def index():\n    user_id = request.cookies.get('user_id')\n    if not user_id:\n        # \u0421\u043e\u0437\u0434\u0430\u0451\u043c \u043d\u043e\u0432\u044b\u0439 ID, \u0435\u0441\u043b\u0438 \u0435\u0433\u043e \u043d\u0435\u0442\n        user_id = '12345'  # \u0413\u0435\u043d\u0435\u0440\u0430\u0446\u0438\u044f ID (\u0437\u0430\u043c\u0435\u043d\u0438\u0442\u0435 \u043d\u0430 \u0440\u0435\u0430\u043b\u044c\u043d\u044b\u0439 \u043c\u0435\u0445\u0430\u043d\u0438\u0437\u043c)\n        response = await make_response('Welcome, new user!')\n        response.set_cookie('user_id', user_id, max_age=3600, secure=True, httponly=True)\n        return response\n    return f'Welcome back, user {user_id}!'\n\nif __name__ == '__main__':\n    app.run()\n```\n\n---\n\n### **6. \u0411\u0435\u0437\u043e\u043f\u0430\u0441\u043d\u043e\u0441\u0442\u044c cookies**\n1. **`HttpOnly`**: \u0414\u0435\u043b\u0430\u0435\u0442 cookie \u043d\u0435\u0434\u043e\u0441\u0442\u0443\u043f\u043d\u044b\u043c \u0434\u043b\u044f JavaScript (\u0437\u0430\u0449\u0438\u0442\u0430 \u043e\u0442 XSS).\n2. **`Secure`**: \u0418\u0441\u043f\u043e\u043b\u044c\u0437\u043e\u0432\u0430\u0442\u044c \u0442\u043e\u043b\u044c\u043a\u043e \u043f\u043e HTTPS.\n3. **`SameSite=Strict`**: \u0417\u0430\u0449\u0438\u0449\u0430\u0435\u0442 \u043e\u0442 CSRF.\n4. **\u0428\u0438\u0444\u0440\u043e\u0432\u0430\u043d\u0438\u0435 ID**: \u0423\u0431\u0435\u0434\u0438\u0442\u0435\u0441\u044c, \u0447\u0442\u043e \u0434\u0430\u043d\u043d\u044b\u0435 \u0432 cookie \u0437\u0430\u0449\u0438\u0449\u0435\u043d\u044b.\n\n---\n\n### **7. \u0410\u043b\u044c\u0442\u0435\u0440\u043d\u0430\u0442\u0438\u0432\u044b cookies**\n- **LocalStorage/SessionStorage**: \u041f\u043e\u0434\u0445\u043e\u0434\u044f\u0442 \u0434\u043b\u044f \u0445\u0440\u0430\u043d\u0435\u043d\u0438\u044f \u0432\u0440\u0435\u043c\u0435\u043d\u043d\u044b\u0445 \u0434\u0430\u043d\u043d\u044b\u0445, \u043d\u043e \u043c\u0435\u043d\u0435\u0435 \u0431\u0435\u0437\u043e\u043f\u0430\u0441\u043d\u044b.\n- **JWT (JSON Web Tokens)**: \u0425\u0440\u0430\u043d\u0435\u043d\u0438\u0435 \u0442\u043e\u043a\u0435\u043d\u043e\u0432 \u0430\u0443\u0442\u0435\u043d\u0442\u0438\u0444\u0438\u043a\u0430\u0446\u0438\u0438 \u0432 cookie.\n\n\u0418\u0441\u043f\u043e\u043b\u044c\u0437\u043e\u0432\u0430\u043d\u0438\u0435 cookies \u043e\u0441\u0442\u0430\u0451\u0442\u0441\u044f \u043d\u0430\u0434\u0451\u0436\u043d\u044b\u043c \u0441\u043f\u043e\u0441\u043e\u0431\u043e\u043c \u0438\u0434\u0435\u043d\u0442\u0438\u0444\u0438\u043a\u0430\u0446\u0438\u0438, \u0435\u0441\u043b\u0438 \u0441\u043e\u0431\u043b\u044e\u0434\u0430\u0442\u044c \u043f\u0440\u0430\u0432\u0438\u043b\u0430 \u0431\u0435\u0437\u043e\u043f\u0430\u0441\u043d\u043e\u0441\u0442\u0438."""

async def init_db():
    global conn
    conn = await aiosqlite.connect("users.db", check_same_thread=False)

asyncio.run(init_db())

async def generate_text(rep):

    try:
        # Здесь необходимо реализовать генерацию ответа
        async with aiofiles.open("tset_text.txt", "r", encoding="utf-8") as f:
            response = await f.read()
    except Exception as e:
        print(e)
        return "Ошибка"


    return response


async def generate_image(repons):
    # Здесь необходимо реализовать генерацию и сохранение изображений в папке image

    return "265083.jpg"

async def add_user(id_value, settings_value, chats_ls_value, chats_value):
    async with aiosqlite.connect('users.db') as db:
        insert_query = '''
        INSERT INTO users (id, settings, chats_ls, chats)
        VALUES (?, ?, ?, ?);
        '''
        await db.execute(insert_query, (id_value, settings_value, chats_ls_value, chats_value))
        await db.commit()


async def get_user_info(user):
    columns = ['id', 'settings', 'chats_ls', 'chats']

    async with conn.execute("SELECT * FROM users WHERE id = ?", (user,)) as cursor:
        row = await cursor.fetchone()

    row_dict = {columns[i]: row[i] for i in range(len(columns))}

    return {'settings': json.loads(row_dict["settings"]),
            'chats_ls': json.loads(row_dict["chats_ls"])}


async def get_chat(user, chat_id):
    async with conn.execute("SELECT chats FROM users WHERE id = ?", (user,)) as cursor:
        row = await cursor.fetchone()

    row = row[0]
    row = json.loads(row)

    return {"chat": row[str(chat_id)]}


async def new_chatt(user, mess, mode):
    async with conn.execute("SELECT chats FROM users WHERE id = ?", (user,)) as cursor:
        row_chats = await cursor.fetchone()

    async with conn.execute("SELECT chats_ls FROM users WHERE id = ?", (user,)) as cursor:
        row_chats_ls = await cursor.fetchone()

    row_chats = row_chats[0]
    row_chats_ls = row_chats_ls[0]


    row_chats = json.loads(row_chats)
    row_chats_ls = json.loads(row_chats_ls)

    if len(mess) > 25:
        mess = mess[0:27]

    if len(row_chats_ls) == 0:
        row_chats_ls["1"] = {"name": mess, "data": mode}
        row_chats["1"] = []
        chat_id = "1"
    else:
        a = []
        for i in row_chats_ls:
            a.append(i)
        chat_id = str(int(a[-1]) + 1)

        row_chats_ls[chat_id] = {"name": mess, "data": mode}
        row_chats[chat_id] = []

    async with conn.execute("UPDATE users SET chats = ?, chats_ls = ? WHERE id = ?",
                            (json.dumps(row_chats, indent=4), json.dumps(row_chats_ls, indent=4), user)) as cursor:
        await conn.commit()

    return {"chat_id": chat_id, "name": row_chats_ls[chat_id]["name"]}


async def massage_generate(chat_id, response, user, mode):
    async with conn.execute("SELECT chats FROM users WHERE id = ?", (user,)) as cursor:
        row_chats = await cursor.fetchone()

    async with conn.execute("SELECT settings FROM users WHERE id = ?", (user,)) as cursor:
        row_set = await cursor.fetchone()

    row_chats = row_chats[0]
    row_chats = json.loads(row_chats)

    row_set = row_set[0]
    row_set = json.loads(row_set)

    mes = row_chats[chat_id]

    if mode == "text":
        mes.append({"role": "user", "content": response})

        param = {
            "mes": mes,
            "param": row_set
        }

        a = await generate_text(param)

        if a == "Ошибка":
            return {"status_code": "error"}

        mes.append({"role": "system", "content": a})

        row_chats[chat_id] = mes

        async with conn.execute("UPDATE users SET chats = ? WHERE id = ?",
                                (json.dumps(row_chats, indent=4), user)) as cursor:
            await conn.commit()

        return {"message": a, "mode": mode}

    else:
        mes.append({"role": "user", "content": response})

        a = await generate_image(response)

        mes.append({"role": "image", "content": a})
        row_chats[chat_id] = mes

        async with conn.execute("UPDATE users SET chats = ? WHERE id = ?",
                                (json.dumps(row_chats, indent=4), user)) as cursor:
            await conn.commit()

        return {"message": a, "mode": mode}


async def del_chat(user, chat_id):
    chat_id = str(chat_id)
    async with conn.execute("SELECT chats FROM users WHERE id = ?", (user,)) as cursor:
        row_chats = await cursor.fetchone()

    async with conn.execute("SELECT chats_ls FROM users WHERE id = ?", (user,)) as cursor:
        row_chats_ls = await cursor.fetchone()

    row_chats = row_chats[0]
    row_chats = json.loads(row_chats)
    del row_chats[chat_id]

    row_chats_ls = row_chats_ls[0]
    row_chats_ls = json.loads(row_chats_ls)
    del row_chats_ls[chat_id]

    async with conn.execute("UPDATE users SET chats = ?, chats_ls = ? WHERE id = ?",
                            (json.dumps(row_chats, indent=4), json.dumps(row_chats_ls, indent=4), user)) as cursor:
        await conn.commit()

    return {"status": "ok"}


async def register(user):
    async with conn.execute("SELECT * FROM users WHERE id = ?", (user,)) as cursor:
        row = await cursor.fetchone()
        if row is None:
            async with conn.execute("INSERT INTO users (id, settings, chats_ls, chats) VALUES (?, ?, ?, ?)",
                                    (user, '{"max_new_tokens": "512","do_sample": false, "top_p": "0.95"}', "{}", "{}")) as cursorr:
                await conn.commit()

            return {"status": "ок"}
    return {"request": "dont_user"}

async def update_set(user, setting):
    async with conn.execute("UPDATE users SET settings = ? WHERE id = ?",
                            (json.dumps(setting, indent=4), user)) as cursor:
        await conn.commit()

    return {"status": "ok"}


@app.route("/")
async def web():
    return await render_template('website/index.html')

@app.route("/registration")
async def reg():
    return await render_template('website/reg.html')


@app.route("/regi", methods=['POST'])
async def regi():
    data = await request.json

    a = await register(data['user'])

    return jsonify(a)


@app.route('/data', methods=['POST'])
async def get_data():
    data = await request.json

    response = data["user"]

    a = await get_user_info(response)

    return jsonify(a)


@app.route('/chat', methods=['POST'])
async def chat():
    data = await request.json

    response = data["message"]
    chat_id = data["chat_id"]
    user = data["user"]
    mode = data["mode"]
    a = await massage_generate(chat_id, response, user, mode)

    return jsonify(a)


@app.route('/get_chat', methods=['POST'])
async def set_chat():
    data = await request.json

    resp = await get_chat(data["user"], data["id"])

    return jsonify(resp)


@app.route('/new_chat', methods=['POST'])
async def new_chat():
    data = await request.json

    response = data["user"]
    mess = data["message"]
    mode = data["mode"]
    s = await new_chatt(response, mess, mode)

    return jsonify(s)


@app.route('/del_chat', methods=['POST'])
async def delchat():
    data = await request.json

    s = await del_chat(data['user'], data['chat_id'])

    return jsonify(s)




@app.route('/update_set', methods=['POST'])
async def update_sett():
    data = await request.json

    resp = await update_set(data["user"], data["set"])

    return jsonify(resp)


@app.route('/get_file/<filename>', methods=['GET'])
async def get_file(filename):
    try:
        filepath = f'image/{filename}'
        return await send_file(filepath)
    except FileNotFoundError:
        abort(404)

@app.route('/download/<filename>', methods=['GET'])
async def download_file(filename):
    try:
        filepath = f'image/{filename}.'
        return await send_from_directory(IMAGE_FOLDER, filename)
    except FileNotFoundError:
        abort(404)

if __name__ == "__main__":
    app.run(debug=True, host="127.0.0.1", port=5555)
    # app.run(debug=False, host="0.0.0.0", port='443', ssl_context='adhoc')
