from fastapi import FastAPI
from pydantic import BaseModel
from typing import Optional
import mysql.connector
from datetime import date
import os
from dotenv import load_dotenv
from fastapi.middleware.cors import CORSMiddleware

load_dotenv()

app = FastAPI(title="KasRW API")

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class Transaksi(BaseModel):
    tanggal: date
    keterangan: str
    jenis: str
    jumlah: float
    admin: Optional[str] = None

def get_db():
    return mysql.connector.connect(
        host=os.getenv("DB_HOST"),
        user=os.getenv("DB_USER"),
        password=os.getenv("DB_PASSWORD"),
        database=os.getenv("DB_NAME")
    )

@app.get("/transaksi")
def get_transaksi():
    db = get_db()
    cursor = db.cursor(dictionary=True)
    cursor.execute("SELECT * FROM transaksi ORDER BY created_at DESC")
    data = cursor.fetchall()
    cursor.close()
    db.close()
    return data

@app.post("/transaksi")
def create_transaksi(trans: Transaksi):
    db = get_db()
    cursor = db.cursor()
    sql = """INSERT INTO transaksi (tanggal, keterangan, jenis, jumlah, admin) 
             VALUES (%s, %s, %s, %s, %s)"""
    cursor.execute(sql, (trans.tanggal, trans.keterangan, trans.jenis, trans.jumlah, trans.admin))
    db.commit()
    new_id = cursor.lastrowid
    cursor.close()
    db.close()
    return {"id": new_id, "message": "Transaksi berhasil ditambahkan"}

@app.put("/transaksi/{id}")
def update_transaksi(id: int, trans: Transaksi):
    db = get_db()
    cursor = db.cursor()
    sql = """UPDATE transaksi SET tanggal=%s, keterangan=%s, jenis=%s, jumlah=%s, admin=%s 
             WHERE id=%s"""
    cursor.execute(sql, (trans.tanggal, trans.keterangan, trans.jenis, trans.jumlah, trans.admin, id))
    db.commit()
    cursor.close()
    db.close()
    return {"message": "Transaksi berhasil diupdate"}

@app.delete("/transaksi/{id}")
def delete_transaksi(id: int):
    db = get_db()
    cursor = db.cursor()
    cursor.execute("DELETE FROM transaksi WHERE id=%s", (id,))
    db.commit()
    cursor.close()
    db.close()
    return {"message": "Transaksi berhasil dihapus"}

@app.get("/dashboard")
def get_dashboard():
    db = get_db()
    cursor = db.cursor(dictionary=True)
    cursor.execute("SELECT COALESCE(SUM(jumlah),0) as total FROM transaksi WHERE jenis='pemasukan'")
    pemasukan = cursor.fetchone()['total']
    cursor.execute("SELECT COALESCE(SUM(jumlah),0) as total FROM transaksi WHERE jenis='pengeluaran'")
    pengeluaran = cursor.fetchone()['total']
    saldo = pemasukan - pengeluaran
    cursor.close()
    db.close()
    return {
        "total_pemasukan": float(pemasukan),
        "total_pengeluaran": float(pengeluaran),
        "saldo_akhir": float(saldo)
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)