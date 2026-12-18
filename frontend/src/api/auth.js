import { request } from "./client";

const post = (path, json) => request(path, { json, auth: false });

export const register = (email, password) =>
  post("/auth/register", { email, password });

export const verifyOtp = (email, otp) =>
  post("/auth/verify-otp", { email, otp });

export const resendOtp = (email) => post("/auth/resend-otp", { email });

export const login = (email, password) =>
  post("/auth/login", { email, password });

export const forgotPassword = (email) =>
  post("/auth/forgot-password", { email });

export const resetPassword = (email, otp, newPassword) =>
  post("/auth/reset-password", {
    email,
    otp,
    new_password: newPassword,
  });
