package dz.support.bot;

import android.app.Activity;
import android.content.Context;
import android.content.SharedPreferences;
import android.os.Bundle;
import android.text.TextUtils;
import android.view.Gravity;
import android.view.KeyEvent;
import android.view.View;
import android.view.inputmethod.EditorInfo;
import android.widget.Button;
import android.widget.EditText;
import android.widget.LinearLayout;
import android.widget.ScrollView;
import android.widget.TextView;
import android.widget.Toast;

import org.json.JSONObject;

import java.io.BufferedReader;
import java.io.InputStreamReader;
import java.io.OutputStream;
import java.net.HttpURLConnection;
import java.net.URL;
import java.nio.charset.StandardCharsets;
import java.util.UUID;
import java.util.concurrent.ExecutorService;
import java.util.concurrent.Executors;

public class MainActivity extends Activity {
    private static final String PREFS = "dz_support";
    private static final String CUSTOMER_ID = "customer_id";

    private final ExecutorService executor = Executors.newSingleThreadExecutor();
    private LinearLayout chatContainer;
    private ScrollView chatScroll;
    private EditText messageInput;
    private Button sendButton;

    @Override
    protected void onCreate(Bundle savedInstanceState) {
        super.onCreate(savedInstanceState);
        setContentView(R.layout.activity_main);

        chatContainer = findViewById(R.id.chatContainer);
        chatScroll = findViewById(R.id.chatScroll);
        messageInput = findViewById(R.id.messageInput);
        sendButton = findViewById(R.id.sendButton);

        sendButton.setOnClickListener(v -> sendMessage());
        messageInput.setOnEditorActionListener((v, actionId, event) -> {
            if (actionId == EditorInfo.IME_ACTION_SEND
                    || (event != null && event.getKeyCode() == KeyEvent.KEYCODE_ENTER
                    && event.getAction() == KeyEvent.ACTION_DOWN)) {
                sendMessage();
                return true;
            }
            return false;
        });

        addMessage("مرحبا! كيف نقدر نعاونك؟", false);
    }

    private void sendMessage() {
        String message = messageInput.getText().toString().trim();
        if (TextUtils.isEmpty(message)) {
            Toast.makeText(this, R.string.empty_message, Toast.LENGTH_SHORT).show();
            return;
        }

        addMessage(message, true);
        messageInput.setText("");
        setSending(true);

        executor.execute(() -> {
            ChatResult result = callApi(message);
            runOnUiThread(() -> {
                setSending(false);
                if (result.error != null) {
                    addMessage(getString(R.string.connection_error), false);
                } else {
                    addMessage(result.reply, false);
                }
            });
        });
    }

    private void setSending(boolean sending) {
        sendButton.setEnabled(!sending);
        messageInput.setEnabled(!sending);
    }

    private ChatResult callApi(String message) {
        HttpURLConnection connection = null;
        try {
            URL url = new URL(BuildConfig.API_BASE_URL + "/chat");
            connection = (HttpURLConnection) url.openConnection();
            connection.setRequestMethod("POST");
            connection.setRequestProperty("Content-Type", "application/json; charset=UTF-8");
            connection.setRequestProperty("Accept", "application/json");
            connection.setConnectTimeout(10000);
            connection.setReadTimeout(10000);
            connection.setDoOutput(true);

            JSONObject body = new JSONObject();
            body.put("message", message);
            body.put("customer_id", getOrCreateCustomerId());

            byte[] payload = body.toString().getBytes(StandardCharsets.UTF_8);
            try (OutputStream output = connection.getOutputStream()) {
                output.write(payload);
            }

            int status = connection.getResponseCode();
            BufferedReader reader = new BufferedReader(new InputStreamReader(
                    status >= 400 ? connection.getErrorStream() : connection.getInputStream(),
                    StandardCharsets.UTF_8));
            StringBuilder response = new StringBuilder();
            String line;
            while ((line = reader.readLine()) != null) {
                response.append(line);
            }
            reader.close();

            if (status >= 400) {
                return new ChatResult(null, "HTTP " + status);
            }

            JSONObject json = new JSONObject(response.toString());
            return new ChatResult(json.optString("reply", getString(R.string.connection_error)), null);
        } catch (Exception e) {
            return new ChatResult(null, e.getMessage());
        } finally {
            if (connection != null) {
                connection.disconnect();
            }
        }
    }

    private String getOrCreateCustomerId() {
        SharedPreferences prefs = getSharedPreferences(PREFS, Context.MODE_PRIVATE);
        String id = prefs.getString(CUSTOMER_ID, null);
        if (id == null) {
            id = "android-" + UUID.randomUUID();
            prefs.edit().putString(CUSTOMER_ID, id).apply();
        }
        return id;
    }

    private void addMessage(String text, boolean fromUser) {
        TextView bubble = new TextView(this);
        bubble.setText(text);
        bubble.setTextSize(16);
        bubble.setTextDirection(View.TEXT_DIRECTION_ANY_RTL);
        bubble.setPadding(dp(14), dp(10), dp(14), dp(10));
        bubble.setTextColor(fromUser ? 0xFFFFFFFF : 0xFF172033);

        LinearLayout.LayoutParams params = new LinearLayout.LayoutParams(
                LinearLayout.LayoutParams.WRAP_CONTENT,
                LinearLayout.LayoutParams.WRAP_CONTENT);
        params.setMargins(dp(4), dp(5), dp(4), dp(5));
        bubble.setLayoutParams(params);

        if (fromUser) {
            bubble.setBackgroundColor(0xFF1769AA);
            params.gravity = Gravity.END;
        } else {
            bubble.setBackgroundColor(0xFFFFFFFF);
            params.gravity = Gravity.START;
            bubble.setElevation(dp(2));
        }

        chatContainer.addView(bubble);
        chatScroll.post(() -> chatScroll.fullScroll(View.FOCUS_DOWN));
    }

    private int dp(int value) {
        return (int) (value * getResources().getDisplayMetrics().density);
    }

    @Override
    protected void onDestroy() {
        super.onDestroy();
        executor.shutdownNow();
    }

    private static class ChatResult {
        final String reply;
        final String error;

        ChatResult(String reply, String error) {
            this.reply = reply;
            this.error = error;
        }
    }
}
