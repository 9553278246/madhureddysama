const express = require('express');
const {
  getAddresses,
  getAddress,
  createAddress,
  updateAddress,
  deleteAddress
} = require('../controllers/addressController');

const router = express.Router();

const { protect } = require('../middleware/auth');

router
  .route('/')
  .get(protect, getAddresses)
  .post(protect, createAddress);

router
  .route('/:id')
  .get(protect, getAddress)
  .put(protect, updateAddress)
  .delete(protect, deleteAddress);

module.exports = router;