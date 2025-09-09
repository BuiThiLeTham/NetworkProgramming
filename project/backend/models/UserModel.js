const db = require("../config/db");

const UserModel = {
  getAll: (callback) => {
    db.query("SELECT * FROM users", callback);
  },

  create: (data, callback) => {
    db.query("INSERT INTO users SET ?", data, callback);
  },

  delete: (id, callback) => {
    db.query("DELETE FROM users WHERE id = ?", [id], callback);
  }
};

module.exports = UserModel;
