module.exports = (io) => {
  io.on("connection", (socket) => {
    console.log("🔌 Client connected:", socket.id);

    socket.on("userAdded", (user) => {
      io.emit("userAdded", user);
    });

    socket.on("userDeleted", (id) => {
      io.emit("userDeleted", id);
    });

    socket.on("disconnect", () => {
      console.log("❌ Client disconnected:", socket.id);
    });
  });
};
