const Voucher = require('../models/Voucher');
const asyncHandler = require('../middleware/async');
const ErrorResponse = require('../utils/errorResponse');

// @desc    Get all vouchers for a user
// @route   GET /api/v1/vouchers
// @access  Private
exports.getVouchers = asyncHandler(async (req, res, next) => {
  const vouchers = await Voucher.find({ users: req.user.id, isActive: true });

  res.status(200).json({
    success: true,
    count: vouchers.length,
    data: vouchers
  });
});

// @desc    Apply voucher code
// @route   POST /api/v1/vouchers/apply
// @access  Private
exports.applyVoucher = asyncHandler(async (req, res, next) => {
  const { code, orderAmount } = req.body;

  // Find voucher by code
  const voucher = await Voucher.findOne({
    code,
    isActive: true,
    validFrom: { $lte: Date.now() },
    validUntil: { $gte: Date.now() },
    $or: [
      { usageLimit: { $exists: false } },
      { usedCount: { $lt: '$usageLimit' } }
    ]
  });

  if (!voucher) {
    return next(new ErrorResponse('Invalid or expired voucher code', 400));
  }

  // Check if user already used this voucher
  if (voucher.users.includes(req.user.id)) {
    return next(new ErrorResponse('You have already used this voucher', 400));
  }

  // Check minimum purchase amount
  if (orderAmount < voucher.minPurchase) {
    return next(
      new ErrorResponse(
        `Minimum purchase amount of ${voucher.minPurchase} required`,
        400
      )
    );
  }

  // Calculate discount
  let discountAmount = 0;
  if (voucher.discountType === 'percentage') {
    discountAmount = (orderAmount * voucher.discountValue) / 100;
    if (voucher.maxDiscount && discountAmount > voucher.maxDiscount) {
      discountAmount = voucher.maxDiscount;
    }
  } else {
    discountAmount = voucher.discountValue;
  }

  res.status(200).json({
    success: true,
    data: {
      voucher,
      discountAmount,
      finalAmount: orderAmount - discountAmount
    }
  });
});