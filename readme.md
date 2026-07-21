# Tower of Hanoi Challenge (河內塔 CTF 挑戰)

本專案為一個基於 **FastAPI** 與 **WebSocket** 的河內塔 (Tower of Hanoi) 互動挑戰平台。使用者可以透過前端視覺化介面進行遊戲，或是編寫自動化腳本 (如 Python 腳本) 透過 WebSocket 連線進行高效率解答以獲取 Flag。

---

## 🌟 專案特點

- **多種難度關卡**：
  - **Easy**：5 個盤子，時間限制 120 秒。
  - **Medium**：8 個盤子，時間限制 120 秒。
  - **Hard**：8 個盤子，時間限制 30 秒（適合自動化腳本挑戰）。
  - **Custom**：自訂盤子數量練習模式（無時間限制與 Flag）。
- **即時 WebSocket 通訊**：提供極低延遲的遊戲狀態同步與動作回應。
- **自動解題腳本範例**：附帶 Python 遞迴求解範例程式 (`sol.py`)。
- **Docker 容器化**：支援一鍵 Docker 與 Docker Compose 快速部署。

---

## 📁 專案結構

```
Hanoi/
├── backend/
│   ├── main.py            # FastAPI 後端主程式 (包含 WebSocket 邏輯)
│   └── requirements.txt   # Python 後端依賴套件
├── frontend/
│   ├── index.html         # 遊戲主要畫面
│   ├── root.html          # 主頁 / 難度選擇選單
│   ├── script.js          # 前端 WebSocket 與動畫繪製邏輯
│   └── style.css          # 前端樣式表
├── tests/                 # 測試資料 (Easy, Medium, Hard)
├── Dockerfile             # 單一 Docker 鏡像構建檔
├── docker-compose.yml     # Docker Compose 服務配置文件
├── sol.py                 # 自動化求解範例腳本 (WebSocket 客戶端)
└── readme.md              # 專案說明文件
```

---

## 🚀 快速開始

### 方式一：使用 Docker Compose 啟動 (推薦)

預設會將容器內部的 `8000` 連線埠對應至宿主機的 `19470` 埠。

```bash
# 構建並啟動容器
docker-compose up -d --build

# 停止容器
docker-compose down
```

啟動後，使用瀏覽器開啟 `http://localhost:19470` 即可開始遊戲。

---

### 方式二：本地手動啟動

#### 1. 安裝依賴套件

請先確保已安裝 Python 3.10+。

```bash
pip install -r backend/requirements.txt
```

#### 2. 啟動 FastAPI 服務

```bash
cd backend
uvicorn main:app --host 0.0.0.0 --port 8000
```

開啟瀏覽器造訪 `http://localhost:8000` 即可存取平台。

---

## 🤖 自動化求解 (Python Solver)

專案目錄下的 `sol.py` 展示了如何使用 Python 的 `websockets` 套件自動解決河內塔問題：

### 安裝必要套件

```bash
pip install websockets certifi
```

### 執行解題腳本

開啟 `sol.py` 並修改裡面的目標 WebSocket URL（例如 `wss://hanoi.littleorange.top/ws/hard` 或本地 `ws://localhost:8000/ws/hard`）：

```bash
python sol.py
```

`sol.py` 會利用經典的遞迴演算法（步數為 $2^n - 1$ 次）快速發送移動指令並在成功後取得 Flag。

---

## 📡 WebSocket 通訊協定說明

連接端點：`/ws/{difficulty}` （`difficulty` 可為 `easy`, `medium`, `hard`, `custom`）

### 1. 伺服器初始發送訊息 (init)
```json
{
  "type": "init",
  "n": 8,
  "time_limit": 30,
  "state": {
    "pegs": [[8, 7, 6, 5, 4, 3, 2, 1], [], []],
    "time_left": 30.0
  }
}
```

### 2. 客戶端發送移動動作 (move)
```json
{
  "action": "move",
  "from": 0,
  "to": 2
}
```

### 3. 伺服器回應狀況
- **同步狀態 (sync)**：移動合法，回傳最新盤子分布。
- **無效移動 (invalid)**：移動違規（如大盤疊小盤）。
- **勝利 (win)**：成功將所有盤子搬移至柱子 2，回傳對應關卡的 Flag。
- **超時 (timeout)**：超過該關卡的時間限制。

---

## 📝 授權與維護

本專案適用於競賽與教學用途（如 APCSS Camp）。
