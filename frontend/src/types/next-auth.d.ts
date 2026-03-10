import NextAuth, { DefaultSession, DefaultUser } from "next-auth";
import { JWT } from "next-auth/jwt";

declare module "next-auth" {
    interface Session {
        accessToken: string;
        user: {
            id: string;
            username: string;
            email: string;
            tier: string;
            isActive: boolean;
        } & DefaultSession["user"];
    }

    interface User extends DefaultUser {
        id: string;
        username: string;
        email: string;
        tier: string;
        isActive: boolean;
        accessToken: string;
    }
}

declare module "next-auth/jwt" {
    interface JWT {
        accessToken: string;
        user: {
            id: string;
            username: string;
            email: string;
            tier: string;
            isActive: boolean;
        };
    }
}
