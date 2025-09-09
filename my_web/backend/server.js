const express = require('express');
const mysql = require('mysql2');
const cors = require('cors');
const http = require('http');
const { Server } = require('socket.io');
require('dotenv').config();

const app = express();
const server = http.createServer(app);
const io = new Server(server, {
  cors: {
    origin: "http://localhost:3000",  // URL frontend React (mặc định port 3000)
    methods: ["GET", "POST"]
  }
});

// Middleware
app.use(cors());
app.use(express.json());  // Parse JSON body

// Kết nối MySQL
const db = mysql.createConnection({
  host: process.env.DB_HOST,
  user: process.env.DB_USER,
  password: process.env.DB_PASSWORD,
  database: process.env.DB_NAME
});

db.connect((err) => {
  if (err) {
    console.error('Lỗi kết nối DB:', err);
    return;
  }
  console.log('Kết nối MySQL thành công!');
});

// API: Lấy danh sách users
app.get('/users', (req, res) => {
  const sql = 'SELECT * FROM users ORDER BY created_at DESC';
  db.query(sql, (err, results) => {
    if (err) {
      return res.status(500).json({ error: err.message });
    }
    res.json(results);
  });
});

// API: Thêm user mới
app.post('/users', (req, res) => {
  const { name, email } = req.body;
  if (!name || !email) {
    return res.status(400).json({ error: 'Name và email là bắt buộc' });
  }
  const sql = 'INSERT INTO users (name, email) VALUES (?, ?)';
  db.query(sql, [name, email], (err, result) => {
    if (err) {
      if (err.code === 'ER_DUP_ENTRY') {
        return res.status(400).json({ error: 'Email đã tồn tại' });
      }
      return res.status(500).json({ error: err.message });
    }
    // Lấy user mới thêm để broadcast
    const newUserId = result.insertId;
    const getNewUserSql = 'SELECT * FROM users WHERE id = ?';
    db.query(getNewUserSql, [newUserId], (err, newUser) => {
      if (err) {
        return res.status(500).json({ error: err.message });
      }
      // Broadcast realtime qua Socket.IO
      io.emit('newUser', newUser[0]);  // Gửi đến tất cả client
      res.status(201).json(newUser[0]);
    });
  });
});

// API: Update user
app.put('/users/:id', (req, res) => {
  const { id } = req.params;
  const { name, email } = req.body;
  if (!name || !email) {
    return res.status(400).json({ error: 'Name và email là bắt buộc' });
  }
  // Kiểm tra user tồn tại
  const checkSql = 'SELECT * FROM users WHERE id = ?';
  db.query(checkSql, [id], (err, results) => {
    if (err) {
      return res.status(500).json({ error: err.message });
    }
    if (results.length === 0) {
      return res.status(404).json({ error: 'User không tồn tại' });
    }
    const sql = 'UPDATE users SET name = ?, email = ? WHERE id = ?';
    db.query(sql, [name, email, id], (err, result) => {
      if (err) {
        if (err.code === 'ER_DUP_ENTRY') {
          return res.status(400).json({ error: 'Email đã tồn tại' });
        }
        return res.status(500).json({ error: err.message });
      }
      // Lấy user đã update để broadcast
      const getUpdatedUserSql = 'SELECT * FROM users WHERE id = ?';
      db.query(getUpdatedUserSql, [id], (err, updatedUser) => {
        if (err) {
          return res.status(500).json({ error: err.message });
        }
        // Broadcast realtime qua Socket.IO
        io.emit('userUpdated', updatedUser[0]);  // Gửi đến tất cả client
        res.json(updatedUser[0]);
      });
    });
  });
});

// API: Delete user
app.delete('/users/:id', (req, res) => {
  const { id } = req.params;
  console.log(`Yêu cầu xóa user với ID: ${id}`); // Log để debug
  // Kiểm tra user tồn tại
  const checkSql = 'SELECT * FROM users WHERE id = ?';
  db.query(checkSql, [id], (err, results) => {
    if (err) {
      console.error('Lỗi kiểm tra user:', err);
      return res.status(500).json({ error: 'Lỗi server: ' + err.message });
    }
    if (results.length === 0) {
      console.log(`User ID ${id} không tồn tại`);
      return res.status(404).json({ error: 'User không tồn tại' });
    }
    const sql = 'DELETE FROM users WHERE id = ?';
    db.query(sql, [id], (err, result) => {
      if (err) {
        console.error('Lỗi xóa user:', err);
        return res.status(500).json({ error: 'Lỗi server: ' + err.message });
      }
      console.log(`User ID ${id} đã xóa thành công`);
      // Broadcast sự kiện xóa qua Socket.IO
      io.emit('userDeleted', { id: Number(id) }); // Đảm bảo ID là số
      res.status(200).json({ message: 'User đã xóa thành công', id: Number(id) });
    });
  });
});
// Socket.IO: Xử lý kết nối client
io.on('connection', (socket) => {
  console.log('Client kết nối:', socket.id);
  socket.on('disconnect', () => {
    console.log('Client ngắt kết nối:', socket.id);
  });
});

const PORT = process.env.PORT || 5000;
server.listen(PORT, () => {
  console.log(`Backend chạy tại http://localhost:${PORT}`);
});
