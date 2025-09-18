const express = require('express');
const {
  getVouchers,
  applyVoucher
} = require('../controllers/voucherController');

const router = express.Router();

const { protect } = require('../middleware/auth');

router.route('/').get(protect, getVouchers);
router.route('/apply').post(protect, applyVoucher);

module.exports = router;