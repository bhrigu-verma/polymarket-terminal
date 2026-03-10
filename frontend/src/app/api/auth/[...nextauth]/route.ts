import NextAuth from "next-auth";
import CredentialsProvider from "next-auth/providers/credentials";

// Force IPv4 for reliable Node.js server-side fetching
const API_BASE = "http://127.0.0.1:8000";

const handler = NextAuth({
    providers: [
        CredentialsProvider({
            name: "Credentials",
            credentials: {
                username: { label: "Username", type: "text" },
                password: { label: "Password", type: "password" },
            },
            async authorize(credentials) {
                console.log("Authorize called with:", credentials?.username);

                if (!credentials?.username || !credentials?.password) {
                    console.log("Missing credentials");
                    return null;
                }

                try {
                    // 1. authenticate
                    console.log(`Connecting to ${API_BASE}/api/v1/users/login`);

                    const res = await fetch(`${API_BASE}/api/v1/users/login`, {
                        method: "POST",
                        headers: { "Content-Type": "application/json" },
                        body: JSON.stringify({
                            username: credentials.username,
                            password: credentials.password,
                        }),
                    });

                    console.log("Login Status:", res.status);

                    if (!res.ok) {
                        const errorText = await res.text();
                        console.error("Login failed response:", errorText);
                        return null;
                    }

                    const tokenData = await res.json();
                    const accessToken = tokenData.access_token;

                    if (!accessToken) {
                        console.error("No access token in response");
                        return null;
                    }

                    // 2. get user details
                    console.log("Fetching user details from /me endpoint...");
                    const userRes = await fetch(`${API_BASE}/api/v1/users/me`, {
                        headers: { Authorization: `Bearer ${accessToken}` },
                    });

                    console.log("User details status:", userRes.status);

                    if (!userRes.ok) {
                        console.error("Failed to fetch user details");
                        return null;
                    }

                    const userData = await userRes.json();
                    console.log("User authenticated:", userData.username);

                    return {
                        id: String(userData.id),
                        username: userData.username,
                        email: userData.email,
                        tier: userData.tier,
                        isActive: userData.is_active,
                        accessToken,
                    };
                } catch (error) {
                    console.error("Auth Exception in authorize():", error);
                    return null;
                }
            },
        }),
    ],
    callbacks: {
        async jwt({ token, user }) {
            if (user) {
                token.accessToken = user.accessToken;
                token.user = {
                    id: user.id,
                    username: user.username,
                    email: user.email,
                    tier: user.tier,
                    isActive: user.isActive,
                };
            }
            return token;
        },
        async session({ session, token }) {
            if (token) {
                session.accessToken = token.accessToken;
                session.user = {
                    ...session.user,
                    ...token.user,
                };
            }
            return session;
        },
    },
    pages: {
        signIn: "/login",
        newUser: "/signup",
    },
    session: {
        strategy: "jwt",
        maxAge: 7 * 24 * 60 * 60, // 7 days
    },
    secret: process.env.NEXTAUTH_SECRET || "dummy-secret-for-dev", // Ensure secret is present
});

export { handler as GET, handler as POST };
