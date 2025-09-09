09/09/2026: my_web </br>
<h1>Trang web cơ bản gồm mô hình 3 lớp: React (frontend) + Node.js/Express (backend) + MySQL (database), có realtime bằng Socket.IO. và đồng bộ hóa.
      <h3>Chức năng chính</h3>
      <ul>
        <li>Thêm / sửa / xóa / xem danh sách người dùng (CRUD).</li>
        <li>Realtime: mọi thay đổi được broadcast tới tất cả client đang kết nối.</li>
        <li>Kiến trúc 3 lớp rõ ràng: Presentation (React) — Business (Express services) — Data (MySQL).</li>
        <li>Đồng bộ hóa dữ liệu: backend viết thay đổi vào MySQL rồi phát event realtime.</li>
      </ul>
 <h4> backend: </h4>
  <ul>
        <li> cd backend</li>
<li>node server.js</li>
  </ul>
   <h4> frontend: </h4>
  <ul>
        <li> cd frontend</li>
<li>npm start</li>
  </ul>

