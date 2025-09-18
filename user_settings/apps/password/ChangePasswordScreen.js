import React, { useState } from "react";
import { View, TextInput, Button, Alert } from "react-native";

export default function ChangePasswordScreen({ userEmail }) {
  const [email, setEmail] = useState(userEmail || "");

  const handleSendEmail = async () => {
    try {
      let response = await fetch("http://127.0.0.1:8000/accounts/send-reset-email/", {
        method: "POST",
        body: new URLSearchParams({ email }),
        headers: { "Content-Type": "application/x-www-form-urlencoded" },
      });
      let data = await response.json();
      Alert.alert(data.message || data.error);
    } catch (error) {
      Alert.alert("Error sending email");
    }
  };

  return (
    <View>
      <TextInput placeholder="Confirm your email" value={email} onChangeText={setEmail} />
      <Button title="Change Password" onPress={handleSendEmail} />
    </View>
  );
}
