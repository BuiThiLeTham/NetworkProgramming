const UserModel = require("../models/UserModel");

exports.getUsers = (req, res) => {
  UserModel.getAll((err, results) => {
    if (err) return res.status(500).json({ error: err });
    res.json(results);
  });
};

exports.addUser = (req, res) => {
  const { name, email } = req.body;
  UserModel.create({ name, email }, (err, result) => {
    if (err) return res.status(500).json({ error: err });
    res.json({ id: result.insertId, name, email });
  });
};

exports.deleteUser = (req, res) => {
  const { id } = req.params;
  UserModel.delete(id, (err, result) => {
    if (err) return res.status(500).json({ error: err });
    res.json({ success: true, id });
  });
};
