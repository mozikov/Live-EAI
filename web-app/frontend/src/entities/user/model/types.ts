export type UserAuthType = {
  access_token: string;
  token_type: string;
};

export type UserSchemaType = {
  user?: UserType;
  isAuth?: boolean;
  _inited: boolean;
};

export type UserAuthDataType = {
  username: string;
  password: string;
};

export type UserRegistrationDataType = {
  email: string;
  full_name?: string;
  age?: number;
  gender?: 'male' | 'female';
  is_employed?: boolean;
  workplace?: string;
  password: string;
  confirm?: string;
  is_agreed: boolean;
  is_studying?: boolean;
  studyplace?: string;
};

export type PermissionType = {
  name: string;
  id: string;
};

export type RoleType = {
  name: string;
  id: string;
  permissions: PermissionType[];
};

export type UserType = {
  email: string;
  is_active: boolean;
  age: number;
  gender: 'male' | 'female';
  full_name: string;
  is_employed?: boolean;
  workplace?: string;
  id: string;
  roles: RoleType[];
};
