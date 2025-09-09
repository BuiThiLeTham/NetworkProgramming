const userDao = require('../dao/userDao');

async function createUser(name, email) {
  // đơn giản: business validation ví dụ
  if (!name || !email) throw new Error('Name and email required');
  const user = await userDao.createUser({ name, email });
  return user;
}

async function listUsers() {
  return userDao.getAllUsers();
}

async function editUser(id, name, email) {
  const updated = await userDao.updateUser(id, { name, email });
  return updated;
}

async function removeUser(id) {
  return userDao.deleteUser(id);
}

module.exports = { createUser, listUsers, editUser, removeUser };
