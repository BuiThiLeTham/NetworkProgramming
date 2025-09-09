require('dotenv').config();
const express = require('express');
const http = require('http');
const { Server } = require('socket.io');
const bodyParser = require('body-parser');
const cors = require('cors');
const { sequelize } = require('./models/index');
const createUserRouter = require('./routes/userRoutes');

const PORT = process.env.PORT || 3001;

async function start() {
  // init sequelize
  try {
    await sequelize.authenticate();
    console.log('DB connected');
    // sync (in dev) - in production, dùng migration
    await sequelize.sync(); 
  } catch (err) {
    console.error('DB connection failed', err);
    process.exit(1);
  }

  const app = express();
  const server = http.createServer(app);
  const io = new Server(server, {
    cors: {
      origin: '*',
      methods: ['GET', 'POST', 'PUT', 'DELETE']
    }
  });

  app.use(cors());
  app.use(bodyParser.json());

  // routes, inject io into router
  app.use('/api/users', createUserRouter(io));

  io.on('connection', socket => {
    console.log('client connected', socket.id);

    socket.on('disconnect', () => {
      console.log('client disconnected', socket.id);
    });

    // optional: client can emit actions via socket if you want (not necessary)
    socket.on('ping', (msg) => {
      console.log('ping from client', msg);
    });
  });

  server.listen(PORT, () => {
    console.log(`Server listening on ${PORT}`);
  });
}

start();
