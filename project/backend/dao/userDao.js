const User = require('../models/UserModel');

async function createUser(data) {
  const user = await User.create(data);
  return user;
}

async function getAllUsers() {
  return User.findAll({ order: [['id', 'ASC']] });
}

async function getUserById(id) {
  return User.findByPk(id);
}

async function updateUser(id, data) {
  const user = await User.findByPk(id);
  if (!user) return null;
  await user.update(data);
  return user;
}

async function deleteUser(id) {
  const user = await User.findByPk(id);
  if (!user) return null;
  await user.destroy();
  return user;
}

module.exports = { createUser, getAllUsers, getUserById, updateUser, deleteUser };
