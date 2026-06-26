# 银河麒麟SDK开发指南3.0
## 6.10 国密加速硬件接口
### 6.10.2 飞腾国密加速硬件接口
飞腾国密加速硬件openssl引擎支持**SM3、SM4、随机数算法**，openssl引擎库地址：`/lib/aarch64-linux-gnu/engines-1.1/scto.so`

#### SM3摘要（openssl接口）
| 接口类型 | 原型 | 描述 | 参数 | 返回值 | 备注 | 子模块 |
| ---- | ---- | ---- | ---- | ---- | ---- | ---- |
| C | `int EVP_DigestInit_ex(EVP_MD_CTX *ctx, const EVP_MD *type,ENGINE *impl);` | 初始化ctx结构体 | ctx：EVP_MD_CTX结构体；type：摘要类型；impl：引擎 | 成功返回1；失败返回非1 | 无 | 密码设施 |
| C | `int EVP_DigestUpdate(EVP_MD_CTX *ctx, const void *d,size_t cnt);` | 进行摘要update计算 | ctx：初始化后的EVP_MD_CTX结构体；d：需计算数据；cnt：数据长度 | 成功返回1；失败返回非1 | 无 | 密码设施 |
| C | `int EVP_DigestFinal_ex(EVP_MD_CTX *ctx, unsigned char *md, unsigned int *s);` | 进行摘要final计算 | ctx：初始化后的EVP_MD_CTX结构体；md：[out]摘要值；s：[out]摘要值长度 | 成功返回1；失败返回非1 | 无 | 密码设施 |

#### SM4加解密（openssl接口）
| 接口类型 | 原型 | 描述 | 参数 | 返回值 | 备注 | 子模块 |
| ---- | ---- | ---- | ---- | ---- | ---- | ---- |
| C | `int EVP_EncryptInit_ex(EVP_CIPHER_CTX *ctx,const EVP_CIPHER *cipher, ENGINE *impl,const unsigned char *key,const unsigned char *iv);` | 初始化ctx为加密结构体 | ctx：EVP_CIPHER_CTX结构体；cipher：对称加密算法；impl：引擎；key：对称密钥；iv：初始向量 | 成功返回1；失败返回非1 | 无 | 密码设施 |
| C | `int EVP_EncryptUpdate(EVP_CIPHER_CTX *ctx, unsigned char *out, int *outl,const unsigned char *in, int inl);` | 加密in中inl字节数据到out | ctx：初始化后加密结构体；in：被加密数据；inl：数据长度；out：加密数据；outl：加密数据长度 | 成功返回1；失败返回非1 | 无 | 密码设施 |
| C | `int EVP_EncryptFinal_ex(EVP_CIPHER_CTX *ctx, unsigned char *out,int *outl);` | 加密最终填充数据 | ctx：初始化后加密结构体；out：加密数据；outl：加密数据长度 | 成功返回1；失败返回非1 | 禁用填充则无加密 | 密码设施 |
| C | `int EVP_DecryptInit_ex(EVP_CIPHER_CTX *ctx,const EVP_CIPHER *cipher, ENGINE *impl,const unsigned char *key,const unsigned char *iv);` | 初始化解密结构体 | ctx：EVP_CIPHER_CTX结构体；cipher：对称加密算法；impl：引擎；key：对称密钥；iv：初始向量 | 成功返回1；失败返回非1 | 无 | 密码设施 |
| C | `int EVP_DecryptUpdate(EVP_CIPHER_CTX *ctx, unsigned char *out,int *outl, const unsigned char *in, int inl);` | 解密in中inl字节数据到out | ctx：初始化后解密结构体；in：被解密数据；inl：数据长度；out：解密数据；outl：解密数据长度 | 成功返回1；失败返回非1 | 无 | 密码设施 |
| C | `int EVP_DecryptFinal_ex(EVP_CIPHER_CTX *ctx, unsigned char *outm,int *outl);` | 数据解密 | ctx：初始化后解密结构体；out：解密数据；outl：解密数据长度 | 成功返回1；失败返回非1 | 无 | 密码设施 |

#### SCTO用户态驱动接口
SCTO用户态驱动适配层提供**硬件管理+算法接口**，支持**SM2、SM3、SM4、随机数**
##### scto库初始化接口
| 接口类型 | 原型 | 描述 | 参数 | 返回值 | 备注 | 子模块 |
| ---- | ---- | ---- | ---- | ---- | ---- | ---- |
| C | `int lib_scto_init()` | scto库初始化 | 无 | 成功≥0；失败其他 | 无 | 密码设施 |

##### SM2接口
| 接口类型 | 原型 | 描述 | 参数 | 返回值 | 备注 | 子模块 |
| ---- | ---- | ---- | ---- | ---- | ---- | ---- |
| C | `int phytium_sm2_enc(uint8_t *src,uint32_t src_len,uint8_t *pub_key,uint32_t pub_key_len,uint8_t *dst,uint32_t *dst_len)` | SM2加密 | src：[in]输入数据；src_len：输入长度；pub_key：[in]公钥；pub_key_len：公钥长度；dst：[out]输出数据；dst_len：[out]输出长度 | 成功0；失败其他 | 多进程多线程；dst_len未赋值 | 密码设施 |
| C | `int phytium_sm2_dec(uint8_t *src,uint32_t src_len,uint8_t *priv_key,uint32_t priv_key_len,uint8_t *dst,uint32_t *dst_len)` | SM2解密 | src：[in]输入数据；src_len：输入长度；priv_key：[in]私钥；priv_key_len：私钥长度；dst：[out]输出数据；dst_len：[out]输出长度 | 成功0；失败其他 | 多进程多线程 | 密码设施 |
| C | `int phytium_sm2_sign(uint8_t *e,uint32_t e_len,uint8_t *priv_key,uint32_t priv_key_len,uint8_t *der_code_out,uint32_t *der_code_out_len)` | SM2签名 | e：[in]e值；e_len：e值长度；priv_key：[in]私钥；priv_key_len：私钥长度；der_code_out：[out]输出数据；der_code_out_len：[out]输出长度 | 成功0；失败其他 | 多进程多线程 | 密码设施 |
| C | `int phytium_sm2_verify(uint8_t *e,uint32_t e_len,uint8_t *pub_key,uint32_t pub_key_len,uint8_t *sign_result,uint32_t sign_result_len)` | SM2验签 | e：[in]e值；e_len：e值长度；pub_key：[in]公钥；pub_key_len：公钥长度；sign_result：签名结果；sign_result_len：签名长度 | 成功0；失败其他 | 多进程多线程 | 密码设施 |

##### SM3接口
| 接口类型 | 原型 | 描述 | 参数 | 返回值 | 备注 | 子模块 |
| ---- | ---- | ---- | ---- | ---- | ---- | ---- |
| C | `int phytium_sm3_dma_init(int *desc_id)` | 初始化SM3加速硬件 | desc_id：[in/out]描述符ID地址 | 成功0；失败其他 | 多进程多线程；最大256描述符 | 密码设施 |
| C | `int phytium_sm3_dma_update(int desc_id, const uint8_t *data, unsigned int len)` | SM3 update | desc_id：描述符ID；data：[in]输入数据；len：输入长度 | 成功0；失败其他 | 多进程多线程；支持分片(256K/512K/1M) | 密码设施 |
| C | `int phytium_sm3_dma_final(int desc_id, uint8_t *out);` | 获取SM3摘要 | desc_id：描述符ID；out：[out]摘要(32字节) | 成功0；失败其他 | 多进程多线程；输出固定32字节 | 密码设施 |

##### SM4接口
| 接口类型 | 原型 | 描述 | 参数 | 返回值 | 备注 | 子模块 |
| ---- | ---- | ---- | ---- | ---- | ---- | ---- |
| C | `int phytium_sm4_init(int* desc_id, uint32_t mode, uint32_t cryptomode, const uint8_t* key, const uint8_t*iv)` | 初始化SM4加速硬件 | desc_id：[in/out]描述符ID；mode：SM4_MODE_ECB/CBC/CTR；cryptomode：SM4_CRYPTO_ENCRYPT/DECRYPT；key：密钥(16字节)；iv：初始向量(16字节) | 成功0；失败其他 | 多进程多线程；最大256描述符 | 密码设施 |
| C | `int phytium_sm4_update(int desc_id, uint8_t* in, uint32_t len, uint8_t* out)` | SM4加解密 | desc_id：描述符ID；in：[in]输入数据；len：[in/out]数据长度；out：[out]加解密数据 | 成功0；失败其他 | 多进程多线程；输出长度=输入长度 | 密码设施 |

##### 随机数接口
| 接口类型 | 原型 | 描述 | 参数 | 返回值 | 备注 | 子模块 |
| ---- | ---- | ---- | ---- | ---- | ---- | ---- |
| C | `int get_rand_data(unsigned char *buf, int len)` | 获取真随机数 | buf：[in]存储地址；len：[in]请求长度 | 返回实际获取长度(可能＜len) | 需多次调用补全 | 密码设施 |

---

### 6.10.3 海光国密接口
海光密码技术HCT提供**密码算法加速引擎、密钥管理**，支持SM2/SM3/SM4
#### 依赖包
`hct 1.0.1`
#### hct库使用接口
| 接口类型 | 原型 | 描述 | 参数 | 返回值 | 备注 | 子模块 |
| ---- | ---- | ---- | ---- | ---- | ---- | ---- |
| C | `int hct_ccp_init(size_t dma_mem_size)` | 初始化hct算法 | dma_mem_size：[in]默认0(2M/ccp) | 成功＞0；失败其他 | 无 | 密码设施 |

##### SM2接口（硬件CCP）
| 接口类型 | 原型 | 描述 | 参数 | 返回值 | 备注 | 子模块 |
| ---- | ---- | ---- | ---- | ---- | ---- | ---- |
| C | `int hct_ccp_sm2_akcipher_init(SM2_CCP_PKEY_CTX *sm2_ctx)` | 初始化sm2_ctx | sm2_ctx：[in]SM2_CCP_PKEY_CTX结构体 | 成功0；失败其他 | 无 | 密码设施 |
| C | `int hct_ccp_sm2_akcipher_encrypt(SM2_CCP_PKEY_CTX *sm2_ctx,const uint8_t *plain, size_t plen,uint8_t *encrypt, size_t *elen);` | SM2加密 | sm2_ctx：[in]结构体(需设公钥64字节)；plain：[in]原文；elen：[out]密文长度 | 成功0；失败其他 | 无需手动分配密钥内存 | 密码设施 |
| C | `int hct_ccp_sm2_akcipher_decrypt(SM2_CCP_PKEY_CTX *sm2_ctx,uint8_t *encrypt, size_t elen,uint8_t *plain, size_t *plen);` | SM2解密 | sm2_ctx：[in]结构体(需设私钥32字节)；encrypt：[in]密文；elen：[in]密文长度；plen：[out]明文长度 | 成功0；失败其他 | 无需手动分配密钥内存 | 密码设施 |
| C | `int hct_ccp_sm2_akcipher_sign(SM2_CCP_PKEY_CTX *sm2_ctx,const unsigned char *dgst, size_t dgstlen,unsigned char *sig, size_t *siglen);` | SM2签名 | sm2_ctx：[in]结构体(需设私钥32字节)；dgst：[in]待签数据；dgstlen：长度；sig：[out]签名；siglen：[out]签名长度 | 成功0；失败其他 | 无预处理，需自行计算 | 密码设施 |
| C | `int hct_ccp_sm2_akcipher_verify(SM2_CCP_PKEY_CTX *sm2_ctx,const unsigned char *dgst, size_t dgstlen,const unsigned char *sig, size_t siglen);` | SM2验签 | sm2_ctx：[in]结构体(需设公钥64字节)；dgst：[in]待签数据；dgstlen：长度；sig：[in]签名；siglen：[in]签名长度 | 成功0；失败其他 | 无预处理，需自行计算 | 密码设施 |
| C | `int hct_ccp_sm2_akcipher_cleanup(SM2_CCP_PKEY_CTX *sm2_ctx);` | 释放sm2_ctx | sm2_ctx：[in]结构体 | 成功0；失败其他 | 无 | 密码设施 |

##### SM3接口
###### 软件接口（AVX加速）
| 接口类型 | 原型 | 描述 | 参数 | 返回值 | 备注 | 子模块 |
| ---- | ---- | ---- | ---- | ---- | ---- | ---- |
| C | `int hct_sw_sm3_digest_init(HCT_SM3_AUTH_CTX *sm3_ctx);` | 初始化sm3_ctx | sm3_ctx：结构体 | 成功0；失败其他 | 无 | 密码设施 |
| C | `int hct_sw_sm3_digest_update(HCT_SM3_AUTH_CTX *sm3_ctx,const void *data, size_t count);` | SM3 update | sm3_ctx：结构体；data：待摘要数据；count：数据长度 | 成功0；失败其他 | 无 | 密码设施 |
| C | `int hct_sw_sm3_digest_final(HCT_SM3_AUTH_CTX *sm3_ctx, unsigned char *md);` | SM3 final | sm3_ctx：结构体；md：[out]摘要(32字节) | 成功0；失败其他 | 提前分配≥32字节内存 | 密码设施 |
| C | `int hct_sw_sm3_digest_cleanup(HCT_SM3_AUTH_CTX *sm3_ctx);` | 释放sm3_ctx | sm3_ctx：结构体 | 成功0；失败其他 | 无 | 密码设施 |
| C | `int hct_sw_sm3_hmac_digest_init(HCT_SM3_AUTH_CTX *sm3_ctx,const unsigned char *key,size_t key_len);` | HMAC-SM3初始化 | sm3_ctx：结构体；key：密钥；key_len：密钥长度 | 成功0；失败其他 | 无 | 密码设施 |
| C | `int hct_sw_sm3_hmac_digest_update(HCT_SM3_AUTH_CTX *sm3_ctx,const void *data, size_t count);` | HMAC-SM3 update | sm3_ctx：结构体；data：待摘要数据；count：数据长度 | 成功0；失败其他 | 无 | 密码设施 |
| C | `int hct_sw_sm3_hmac_digest_final(HCT_SM3_AUTH_CTX *sm3_ctx, unsigned char *md);` | HMAC-SM3 final | sm3_ctx：结构体；md：[out]摘要(32字节) | 成功0；失败其他 | 提前分配≥32字节内存 | 密码设施 |
| C | `int hct_sw_sm3_hmac_digest_cleanup(HCT_SM3_AUTH_CTX *sm3_ctx);` | 释放HMAC-SM3上下文 | sm3_ctx：结构体 | 成功0；失败其他 | 无 | 密码设施 |

###### 硬件接口（CCP）
| 接口类型 | 原型 | 描述 | 参数 | 返回值 | 备注 | 子模块 |
| ---- | ---- | ---- | ---- | ---- | ---- | ---- |
| C | `int hct_ccp_sm3_digest_init(HCT_SM3_AUTH_CTX *sm3_ctx)` | 初始化sm3_ctx | sm3_ctx：结构体 | 成功0；失败其他 | 无 | 密码设施 |
| C | `int hct_ccp_sm3_digest_update(HCT_SM3_AUTH_CTX *sm3_ctx,const void *data, size_t count);` | SM3 update | sm3_ctx：结构体；data：待摘要数据；count：数据长度 | 成功0；失败其他 | 无 | 密码设施 |
| C | `int hct_ccp_sm3_digest_final(HCT_SM3_AUTH_CTX *sm3_ctx, unsigned char *md);` | SM3 final | sm3_ctx：结构体；md：[out]摘要(32字节) | 成功0；失败其他 | 提前分配≥32字节内存 | 密码设施 |
| C | `int hct_ccp_sm3_digest_cleanup(HCT_SM3_AUTH_CTX *sm3_ctx);` | 释放sm3_ctx | sm3_ctx：结构体 | 成功0；失败其他 | 无 | 密码设施 |

##### SM4接口
###### 软件接口（AVX加速）
| 接口类型 | 原型 | 描述 | 参数 | 返回值 | 备注 | 子模块 |
| ---- | ---- | ---- | ---- | ---- | ---- | ---- |
| C | `int hct_sw_sm4_cipher_init(HCT_SM4_CIPHER_CTX *sm4_ctx,const unsigned char *key,enum hct_crypto_cipher_algorithm alg,int enc);` | 初始化SM4上下文 | sm4_ctx：结构体；key：密钥；alg：SM4模式(CBC/CTR/ECB/OFB/CFB)；enc：1加密/0解密 | 成功0；失败其他 | 无 | 密码设施 |
| C | `int hct_sw_sm4_cipher_do_cipher(HCT_SM4_CIPHER_CTX *sm4_ctx,unsigned char *out,uint8_t *iv,const unsigned char *in,size_t inl);` | SM4加解密 | sm4_ctx：结构体；in：数据；inl：长度；out：结果；iv：初始向量(16字节) | 成功0；失败其他 | 无 | 密码设施 |
| C | `int hct_sw_sm4_cipher_cleanup(HCT_SM4_CIPHER_CTX *sm4_ctx);` | 释放SM4上下文 | sm4_ctx：结构体 | 成功0；失败其他 | 无 | 密码设施 |

###### SM4-GCM软件接口
| 接口类型 | 原型 | 描述 | 参数 | 返回值 | 备注 | 子模块 |
| ---- | ---- | ---- | ---- | ---- | ---- | ---- |
| C | `int hct_sw_sm4_gcm_init_key(HCT_SM4_GCM_CIPHER_CTX *gctx, const uint8_t *key, const uint8_t *iv, int enc);` | 初始化GCM上下文 | gctx：结构体；key：密钥；iv：初始向量；enc：1加密/0解密 | 成功≥0；失败其他 | 无 | 密码设施 |
| C | `int hct_sw_sm4_gcm_cleanup(HCT_SM4_GCM_CIPHER_CTX *gctx);` | 释放GCM上下文 | gctx：结构体 | 成功≥0；失败其他 | 无 | 密码设施 |
| C | `int hct_sw_sm4_gcm_cipher(HCT_SM4_GCM_CIPHER_CTX *gctx, uint8_t *out, uint8_t *in, size_t len);` | GCM加解密 | gctx：结构体；in：数据；len：长度；out：结果 | 成功≥0；失败其他 | 无 | 密码设施 |
| C | `int hct_sw_sm4_gcm_ctrl(HCT_SM4_GCM_CIPHER_CTX *gctx, int type, int arg, void *ptr);` | GCM控制 | gctx：结构体；type：INIT/SET_TAG/GET_TAG/SET_IVLEN；arg：tag长度；ptr：tag数据 | 成功≥0；失败其他 | 无 | 密码设施 |
| C | `int hct_sw_sm4_gcm_cipher_dupctx(HCT_SM4_GCM_CIPHER_CTX *to_gctx, HCT_SM4_GCM_CIPHER_CTX *from_gctx);` | 复制GCM上下文 | to_gctx：目标；from_gctx：源 | 成功≥0；失败其他 | 无 | 密码设施 |

###### 硬件接口（CCP）
| 接口类型 | 原型 | 描述 | 参数 | 返回值 | 备注 | 子模块 |
| ---- | ---- | ---- | ---- | ---- | ---- | ---- |
| C | `hct_ccp_sm4_cipher_init(HCT_SM4_CIPHER_CTX *sm4_ctx,const unsigned char *key,enum hct_crypto_cipher_algorithm alg,int enc);` | 初始化SM4上下文 | sm4_ctx：结构体；key：密钥；alg：SM4模式；enc：1加密/0解密 | 成功0；失败其他 | 无 | 密码设施 |
| C | `int hct_ccp_sm4_cipher_do_cipher(HCT_SM4_CIPHER_CTX *sm4_ctx,unsigned char *out,uint8_t *iv,const unsigned char *in,size_t inl);` | SM4加解密 | sm4_ctx：结构体；in：数据；inl：长度；out：结果；iv：初始向量(16字节) | 成功0；失败其他 | 无 | 密码设施 |
| C | `int hct_ccp_sm4_cipher_cleanup(HCT_SM4_CIPHER_CTX *sm4_ctx);` | 释放SM4上下文 | sm4_ctx：结构体 | 成功0；失败其他 | 无 | 密码设施 |

##### 随机数接口
| 接口类型 | 原型 | 描述 | 参数 | 返回值 | 备注 | 子模块 |
| ---- | ---- | ---- | ---- | ---- | ---- | ---- |
| C | `int hct_ccp_sm2_akcipher_generate_rand(SM2_CCP_PKEY_CTX *sm2_ctx,unsigned char *rand,size_t *rlen);` | 生成随机数 | sm2_ctx：结构体；rand：[out]随机数；rlen：[out]长度 | 成功0；失败其他 | 仅生成32字节 | 密码设施 |
| C | `int ccp_rand_get(uint8_t *buf, uint32_t len);` | 生成随机数 | buf：[in/out]存储；len：长度 | 成功0；失败＜0 | 兼容老接口，不推荐使用 | 密码设施 |

---

### 6.10.4 兆芯国密接口
兆芯GMI国密接口提供**openssl引擎、单独开发库zx_gmilib**，仅Linux 64位支持，兼容Openssl格式
#### 依赖包
- `zx-gmilib 1.4.0.0-0k1.0`及以上
- `openssl_1.1.1f-1kylin2.17k0.8`及以上
#### 示例路径
`/usr/share/zx-gmilib/example`
#### openssl引擎
引擎库地址：`/usr/lib/x86_64-linux-gnu/engines-1.1/gmi.so`，支持SM3/SM4
##### SM3摘要（openssl接口）
同飞腾SM3 openssl接口（`EVP_DigestInit_ex/EVP_DigestUpdate/EVP_DigestFinal_ex`）
##### SM4加解密（openssl接口）
同飞腾SM4 openssl接口（`EVP_EncryptInit_ex/Update/Final`、`EVP_DecryptInit_ex/Update/Final`）

#### 用户层API接口
##### SM2接口（仅KX-6000G及以上CPU支持）
| 接口类型 | 原型 | 描述 | 参数 | 返回值 | 备注 | 子模块 |
| ---- | ---- | ---- | ---- | ---- | ---- | ---- |
| C | `int zx_sm2_init()` | 检查SM2支持 | 无 | 1支持/0不支持 | 无 | 密码设施 |
| C | `int zx_sm2_sign(unsigned char *hash,unsigned char *prikey,unsigned char *sig,size_t *siglen);` | SM2签名 | hash：预处理2结果；prikey：私钥；sig：[out]签名；siglen：[out]签名长度 | 1成功/0失败 | 无 | 密码设施 |
| C | `int zx_sm2_verify(unsigned char *hash,unsigned char *pubkey,unsigned char *sig,size_t siglen);` | SM2验签 | hash：预处理2结果；pubkey：公钥；sig：签名；siglen：签名长度 | 1成功/0失败 | 无 | 密码设施 |
| C | `int zx_sm2_encrypt(unsigned char *msg,size_t msg_len,unsigned char *pubkey,unsigned char *cipher,size_t *cipher_len);` | SM2加密 | msg：明文；msg_len：长度；pubkey：公钥；cipher：[out]密文；cipher_len：[out]密文长度 | 1成功/0失败 | 无 | 密码设施 |
| C | `int zx_sm2_decrypt(unsigned char *cipher,size_t cipher_len,unsigned char *prikey,unsigned char *plaintext,size_t *plaintext_len);` | SM2解密 | cipher：密文；cipher_len：长度；prikey：私钥；plaintext：[out]明文；plaintext_len：[out]明文长度 | 1成功/0失败 | 无 | 密码设施 |
| C | `int zx_sm2_generate_key(SM2_KEY *keypair);` | 生成SM2密钥 | keypair：[out]密钥对 | 1成功/0失败 | 私钥32字节 | 密码设施 |

##### SM3接口
| 接口类型 | 原型 | 描述 | 参数 | 返回值 | 备注 | 子模块 |
| ---- | ---- | ---- | ---- | ---- | ---- | ---- |
| C | `int gmi_sm3_init(SM3_CTX *sm3_context);` | 初始化SM3 | sm3_context：上下文 | 1成功/0失败 | 无 | 密码设施 |
| C | `int gmi_sm3_update(SM3_CTX *sm3_context, const void *data_,size_t len);` | SM3 update | sm3_context：上下文；data_：数据；len：长度 | 1成功/0失败 | 可多次调用 | 密码设施 |
| C | `int gmi_sm3_final(SM3_CTX *sm3_context, unsigned char *md);` | SM3 final | sm3_context：上下文；md：[out]摘要 | 1成功/0失败 | 无 | 密码设施 |
| C | `int gmi_sm3(SM3_CTX *sm3_context, unsigned char *InBuf, size_t len, unsigned char *OutBuf);` | 一键SM3计算 | sm3_context：上下文；InBuf：数据；len：长度；OutBuf：[out]摘要 | 1成功/0失败 | 无 | 密码设施 |

##### SM4接口
| 接口类型 | 原型 | 描述 | 参数 | 返回值 | 备注 | 子模块 |
| ---- | ---- | ---- | ---- | ---- | ---- | ---- |
| C | `int SM4_Init(SM4_CTX *sm4_context, const unsigned int cipher_mode, const unsigned char *key,const unsigned char *iv, int enc)` | 初始化SM4 | sm4_context：上下文；cipher_mode：ECB/CBC/CFB/OFB/CTR；key：密钥；iv：初始向量；enc：1加密/0解密 | 1成功/0失败 | 无 | 密码设施 |
| C | `int SM4_Update(SM4_CTX *sm4_context, unsigned char *out, int *outl, const unsigned char *in,int inl)` | SM4 update | sm4_context：上下文；in：数据；inl：长度；out：结果；outl：结果长度 | 1成功/0失败 | 无 | 密码设施 |
| C | `int SM4_Final(SM4_CTX *sm4_context, unsigned char *out,int *outl)` | SM4 final | sm4_context：上下文；out：结果；outl：结果长度 | 1成功/0失败 | 无 | 密码设施 |
| C | `int SM4_set_padding(SM4_CTX *sm4_context, int pad)` | 设置填充 | sm4_context：上下文；pad：1填充/0不填充 | 1成功/0失败 | 无 | 密码设施 |
| C | `int gmi_sm4(SM4_CTX *sm4_context, unsigned char *in_data, int inl, unsigned char *iv, int mode, unsigned char *key,int encrypt, int pad, unsigned char *out_data, int *outl)` | 一键SM4加解密 | 全参数传入 | 1成功/0失败 | 无 | 密码设施 |

##### 随机数接口
| 接口类型 | 原型 | 描述 | 参数 | 返回值 | 备注 | 子模块 |
| ---- | ---- | ---- | ---- | ---- | ---- | ---- |
| C | `int zx_rng_support_check(void);` | 检查随机数支持 | 无 | 1支持/0不支持 | 无 | 密码设施 |
| C | `void zx_rand(size_t size, void *result);` | 生成随机数 | size：长度；result：[out]存储地址 | 无 | 无 | 密码设施 |

---

### 6.10.5 龙芯3a5000国密接口
支持SM2/SM3/SM4/随机数，遵循SDF标准接口
#### 依赖包
`westone-3a5000sdf_1.1.0`
#### 使用说明路径
`/opt/westone`
#### 龙芯密码设备使用接口
| 接口类型 | 原型 | 描述 | 参数 | 返回值 | 备注 | 子模块 |
| ---- | ---- | ---- | ---- | ---- | ---- | ---- |
| C | `int SDF_OpenDevice(void **phDeviceHandle);` | 打开设备 | phDeviceHandle：[out]设备句柄 | 成功0；失败错误码 | 句柄由函数初始化 | 密码设施 |
| C | `int SDF_CloseDevice(void *phDeviceHandle);` | 关闭设备 | phDeviceHandle：[in]设备句柄 | 成功0；失败错误码 | 无 | 密码设施 |
| C | `int SDF_OpenSession(void *hDeviceHandle, void **phSessionHandle);` | 创建会话 | hDeviceHandle：[in]设备句柄；phSessionHandle：[out]会话句柄 | 成功0；失败错误码 | 最大32个会话 | 密码设施 |
| C | `int SDF_CloseSession(void *hSessionHandle);` | 关闭会话 | hSessionHandle：[in]会话句柄 | 成功0；失败错误码 | 无 | 密码设施 |

#### 龙芯密钥操作接口
| 接口类型 | 原型 | 描述 | 参数 | 返回值 | 备注 | 子模块 |
| ---- | ---- | ---- | ---- | ---- | ---- | ---- |
| C | `int SDF_ImportKey (void *hSessionHandle,unsigned char *pucKey,unsigned int uiKeyLength,void **phKeyHandle);` | 导入会话密钥 | hSessionHandle：[in]会话句柄；pucKey：[in]密钥明文；uiKeyLength：密钥长度；phKeyHandle：[out]密钥句柄 | 成功0；失败错误码 | 无 | 密码设施 |
| C | `int SDF_DestoryKey (void *hSessionHandle,void *phKeyHandle);` | 销毁密钥 | hSessionHandle：[in]会话句柄；phKeyHandle：[in]密钥句柄 | 成功0；失败错误码 | 无 | 密码设施 |

#### SM2接口
| 接口类型 | 原型 | 描述 | 参数 | 返回值 | 备注 | 子模块 |
| ---- | ---- | ---- | ---- | ---- | ---- | ---- |
| C | `int SDF_ExternalEncrypt_ECC(void *hSessionHandle,unsigned int uiAlgID,ECCrefPublicKey *pucPublicKey,unsigned char *pucData,unsigned int uiDataLength,ECCCipher *pucEncData);` | ECC公钥加密 | hSessionHandle：[in]会话句柄；uiAlgID：算法ID；pucPublicKey：[in]公钥；pucData：[in]明文；uiDataLength：长度；pucEncData：[out]密文 | 成功0；失败其他 | 明文≤1024字节 | 密码设施 |
| C | `int SDF_ExternalDecrypt_ECC(void *hSessionHandle,unsigned int uiAlgID,ECCrefPrivateKey *pucPrivateKey,ECCCipher *pucEncData,unsigned char *pucData,unsigned int *puiDataLength);` | ECC私钥解密 | hSessionHandle：[in]会话句柄；uiAlgID：算法ID；pucPrivateKey：[in]私钥；pucEncData：[in]密文；pucData：[out]明文；puiDataLength：[out]明文长度 | 成功0；失败其他 | 无 | 密码设施 |
| C | `int SDF_ExternalSign_ECC(void *hSessionHandle,unsigned int uiAlgID,ECCrefPrivateKey *pucPrivateKey,unsigned char *pucData,unsigned int uiDataLength,ECCSignature *pucSignature);` | ECC私钥签名 | hSessionHandle：[in]会话句柄；uiAlgID：算法ID；pucPrivateKey：[in]私钥；pucData：[in]数据；uiDataLength：长度；pucSignature：[out]签名 | 成功0；失败其他 | 外部完成杂凑 | 密码设施 |
| C | `int SDF_ExternalVerify_ECC(void *hSessionHandle,unsigned int uiAlgID,ECCrefPublicKey *pucPublicKey,unsigned char *pucDataInput,unsigned int uiInputLength,ECCSignature *pucSignature);` | ECC公钥验签 | hSessionHandle：[in]会话句柄；uiAlgID：算法ID；pucPublicKey：[in]公钥；pucDataInput：[in]数据；uiInputLength：长度；pucSignature：[in]签名 | 成功0；失败其他 | 外部完成杂凑 | 密码设施 |

#### SM3接口
| 接口类型 | 原型 | 描述 | 参数 | 返回值 | 备注 | 子模块 |
| ---- | ---- | ---- | ---- | ---- | ---- | ---- |
| C | `int SDF_HashInit(void *hSessionHandle,unsigned int uiAlgID,ECCrefPublicKey *pucPublicKey,unsigned char *pucID,unsigned int uiIDLength);` | 杂凑初始化 | hSessionHandle：[in]会话句柄；uiAlgID：算法ID；pucPublicKey：[in]公钥；pucID：[in]ID；uiIDLength：ID长度 | 成功0；失败其他 | ID可设常量 | 密码设施 |
| C | `int SDF_HashUpdate(void *hSessionHandle,unsigned char *pucData,unsigned int uiDataLength);` | 杂凑update | hSessionHandle：[in]会话句柄；pucData：[in]数据；uiDataLength：长度 | 成功0；失败其他 | 无 | 密码设施 |
| C | `int SDF_HashFinal(void *hSessionHandle,unsigned char *pucHash,unsigned int *puiHashLength);` | 杂凑final | hSessionHandle：[in]会话句柄；pucHash：[out]摘要；puiHashLength：[out]摘要长度 | 成功0；失败其他 | 无 | 密码设施 |

#### SM4接口
| 接口类型 | 原型 | 描述 | 参数 | 返回值 | 备注 | 子模块 |
| ---- | ---- | ---- | ---- | ---- | ---- | ---- |
| C | `int SDF_Encrypt(void *hSessionHandle,void *hKeyHandle,unsigned int uiAlgID,unsigned char *pucIV,unsigned char *pucData,unsigned int uiDataLength,unsigned char *pucEncData,unsigned int *puiEncDataLength);` | 对称加密 | hSessionHandle：[in]会话句柄；hKeyHandle：[in]密钥句柄；uiAlgID：算法ID；pucIV：[in/out]初始向量；pucData：[in]明文；uiDataLength：长度；pucEncData：[out]密文；puiEncDataLength：[out]密文长度 | 成功0；失败其他 | 无填充；数据为分组整数倍；≤3968字节 | 密码设施 |
| C | `int SDF_Decrypt (void *hSessionHandle,void *hKeyHandle,unsigned int uiAlgID,unsigned char *pucIV,unsigned char *pucEncData,unsigned int uiEncDataLength,unsigned char *pucData,unsigned int *puiDataLength);` | 对称解密 | hSessionHandle：[in]会话句柄；hKeyHandle：[in]密钥句柄；uiAlgID：算法ID；pucIV：[in/out]初始向量；pucEncData：[in]密文；uiEncDataLength：长度；pucData：[out]明文；puiDataLength：[out]明文长度 | 成功0；失败其他 | 无填充；数据为分组整数倍；≤3968字节 | 密码设施 |

#### 随机数接口
| 接口类型 | 原型 | 描述 | 参数 | 返回值 | 备注 | 子模块 |
| ---- | ---- | ---- | ---- | ---- | ---- | ---- |
| C | `int SDF_GenerateRandom (void *hSessionHandle,unsigned int uiLength,unsigned char *pucRandom);` | 生成随机数 | hSessionHandle：[in]会话句柄；uiLength：长度(≥8字节)；pucRandom：[out]随机数 | 成功0；失败其他 | 无 | 密码设施 |

---

## 6.11 账户安全
### 6.11.1 认证调用接口
头文件：`security/pam_appl.h`、`security/pam_misc.h`
依赖包：开发`libpam0g-dev`，运行`libpam0g`
| 接口类型 | 原型 | 描述 | 参数 | 返回值 | 备注 | 子模块 |
| ---- | ---- | ---- | ---- | ---- | ---- | ---- |
| C | `int pam_start(const char service_name, const char user, const struct pam_conv pam_conversation, pam_handle_t *pamh)` | 初始化PAM认证 | service_name：程序名；user：用户；pam_conversation：对话结构体；pamh：认证结构体 | 成功PAM_SUCCESS；失败PAM_ABORT等 | 无 | 认证管理 |
| C | `int pam_authenticate(pam_handle_t *pamh, int flags)` | PAM身份认证 | pamh：初始化句柄；flags：认证标记 | 成功PAM_SUCCESS；失败PAM_AUTH_ERR等 | 无 | 认证管理 |
| C | `int pam_acct_mgmt(pam_handle_t *pamh, int flags)` | 账户合法性检查 | pamh：初始化句柄；flags：认证标记 | 成功PAM_SUCCESS；失败PAM_ACCT_EXPIRED等 | 无 | 认证管理 |
| C | `int pam_open_session(pam_handle_t *pamh, int flags)` | 打开用户会话 | pamh：初始化句柄；flags：认证标记 | 成功PAM_SUCCESS；失败PAM_SESSION_ERR等 | 无 | 认证管理 |
| C | `int pam_close_session(pam_handle_t *pamh, int flags)` | 关闭用户会话 | pamh：初始化句柄；flags：认证标记 | 成功PAM_SUCCESS；失败PAM_SESSION_ERR等 | 无 | 认证管理 |
| C | `int pam_end(pam_handle_t *pamh, int pam_status)` | 结束PAM认证 | pamh：初始化句柄；pam_status：最后返回值 | 成功PAM_SUCCESS；失败PAM_SYSTEM_ERR | 无 | 认证管理 |

### 6.11.2 认证实现接口
| 接口类型 | 原型 | 描述 | 参数 | 返回值 | 备注 | 子模块 |
| ---- | ---- | ---- | ---- | ---- | ---- | ---- |
| C | `int pam_sm_authenticate(pam_handle_t *pamh, int flags, int argc,const char **argv)` | PAM认证模块实现 | pamh/flags/argc/argv：传入参数 | 成功PAM_SUCCESS；失败PAM_AUTH_ERR等 | 需自行实现 | 认证管理 |
| C | `int pam_sm_acct_mgmt(pam_handle_t *pamh, int flags, int argc, const char **argv)` | 账户管理模块实现 | 同上 | 成功PAM_SUCCESS；失败PAM_PERM_DENIED等 | 需自行实现 | 认证管理 |
| C | `int pam_sm_chauthtok(pam_handle_t *pamh, int flags, int argc, const char **argv)` | 口令管理模块实现 | 同上 | 成功PAM_SUCCESS；失败PAM_AUTHTOK_LOCK_BUSY等 | 需自行实现 | 认证管理 |
| C | `int pam_sm_open_session(pam_handle_t *pamh, int flags, int argc, const char **argv)` | 会话打开模块实现 | 同上 | 成功PAM_SUCCESS；失败PAM_SESSION_ERR | 需自行实现 | 认证管理 |
| C | `int pam_sm_close_session(pam_handle_t *pamh, int flags, int argc, const char **argv)` | 会话关闭模块实现 | 同上 | 成功PAM_SUCCESS；失败PAM_SESSION_ERR | 需自行实现 | 认证管理 |

---

## 6.12 安全模块
### 6.12.1 LSM安全模块
头文件：`#include <linux/security_ops.h>`
| 接口类型 | 原型 | 描述 | 参数 | 返回值 | 备注 | 子模块 |
| ---- | ---- | ---- | ---- | ---- | ---- | ---- |
| C | `int security_add_external_ops(struct security_operations *ops)` | 添加自定义LSM模块 | ops：钩子函数集合 | 0成功；-errno失败 | 无 | LSM安全模块 |
| C | `void security_del_external_ops(struct security_operations *ops)` | 删除自定义LSM模块 | ops：钩子函数集合 | 无 | 需与添加时一致 | LSM安全模块 |

---

## 6.13 密钥管理
基于`libkeyutils`，提供密钥增删改查
头文件：`/usr/include/keyutils.h`
依赖包：开发`libkeyutils-dev`，运行`libkeyutils1`
### 6.13.1 进程密钥管理
| 接口类型 | 原型 | 描述 | 参数 | 返回值 | 备注 | 子模块 |
| ---- | ---- | ---- | ---- | ---- | ---- | ---- |
| C | `key_serial_t add_key(const char *type,const char *description,const void *payload,size_t plen,key_serial_t ringid);` | 添加进程密钥 | type：密钥类型；description：描述；payload：数据；plen：长度；ringid：密钥环ID | ＞0成功；＜0失败 | 无 | 进程密钥管理 |
| C | `long keyctl_search(key_serial_t ringid,const char *type,const char *description,key_serial_t destringid);` | 查询密钥ID | ringid：密钥环ID；type：类型；description：描述；destringid：限定ID | ＞0成功；＜0失败 | 无 | 进程密钥管理 |
| C | `long keyctl_read(key_serial_t id, char *buffer, size_t buflen);` | 读取密钥内容 | id：密钥ID；buffer：存储缓冲区；buflen：缓冲区大小 | ＞0实际长度；＜0失败 | 缓冲区需足够大 | 进程密钥管理 |
| C | `long keyctl_update(key_serial_t id, const void *payload, size_t plen);` | 更新密钥内容 | id：密钥ID；payload：新数据；plen：长度 | 0成功；＜0失败 | 无 | 进程密钥管理 |
| C | `long keyctl_unlink(key_serial_t id, key_serial_t ringid);` | 删除密钥 | id：密钥ID；ringid：密钥环ID | ≥0成功；＜0失败 | 无 | 进程密钥管理 |

#### 示例代码
```c
#include <stdio.h>
#include <string.h>
#include <stdlib.h>
#include <keyutils.h>

int main() {
    key_serial_t key;
    const char *key_type = "user";
    const char *key_description = "my_key_description";
    const char *key_payload = "my_secret_payload";

    // 添加密钥
    key = add_key(key_type, key_description, key_payload, strlen(key_payload), KEY_SPEC_PROCESS_KEYRING);
    if (key < 0) { perror("add_key"); return EXIT_FAILURE; }
    printf("created key: %d\n", (int)key);

    // 查询密钥
    long key_find = keyctl_search(KEY_SPEC_PROCESS_KEYRING, "user", "my_key_description", 0);
    if (key_find < 0){ perror("keyctl_search"); return EXIT_FAILURE; }
    printf("find key:%ld\n", key_find);

    // 读取密钥
    char buffer[128];
    ssize_t read_len = keyctl_read(key, buffer, sizeof(buffer));
    if (read_len < 0) { perror("Failed to read key"); return EXIT_FAILURE; }
    buffer[read_len] = '\0';
    printf("Key data: %s\n", buffer);

    // 更新密钥
    char new_payload[]="my_new_secret_payload";
    int ret_update = keyctl_update(key, new_payload, strlen(new_payload));
    if(ret_update < 0){ perror("keyctl_update"); return EXIT_FAILURE; }
    printf("update key %d success\n", (int)key);

    // 删除密钥
    long key_delete=keyctl_unlink(key_find, KEY_SPEC_PROCESS_KEYRING);
    if(key_delete < 0 ){ perror("keyctl_unlink"); return EXIT_FAILURE; }
    printf("delete key:%ld\n", key_find);

    return EXIT_SUCCESS;
}
```
#### 编译命令
`gcc -o keyutils-example-process libkeyutils-example-process.c -lkeyutils`

---

## 7 通用中间层方案
### 7.1 功能
1. **外设调用权限**：解决网页应用访问本地资源权限问题
2. **统一调用接口**：统一接口/参数/返回值，减少适配
3. **配置文件**：快速接入已适配外设驱动
### 7.2 支持外设
#### 7.2.1 身份证读卡器
| 接口 | 语言 | 入参 | 返回值 | 备注 |
| ---- | ---- | ---- | ---- | ---- |
| open(devpath) | JS | devpath：设备路径 | 0成功/-1失败 | WebSocket/HTTP接口 |
| close(devpath) | JS | devpath：设备路径 | 0成功/-1失败 | WebSocket/HTTP接口 |
| readCard() | JS | 无 | 成功返回身份信息(base64)；失败-1 | WebSocket/HTTP接口 |

#### 7.2.2 扫描仪
| 接口 | 语言 | 入参 | 返回值 | 备注 |
| ---- | ---- | ---- | ---- | ---- |
| scanOpen(devpath) | JS | devpath：设备路径 | 0成功/-1失败 | WebSocket/HTTP接口 |
| scanClose(devpath) | JS | devpath：设备路径 | 0成功/-1失败 | WebSocket/HTTP接口 |
| scanOne() | JS | 无 | 成功返回PDF路径；失败-1 | WebSocket/HTTP接口 |
| scanAll(type) | JS | type：0单面/1双面 | 成功返回PDF路径；失败-1 | WebSocket/HTTP接口 |

#### 7.2.3 打印机
| 接口 | 语言 | 入参 | 返回值 | 备注 |
| ---- | ---- | ---- | ---- | ---- |
| setPrinterOptions() | JS | 页数/纸张/布局/双面 | 0成功/-1失败 | WebSocket/HTTP接口 |
| getPrinterList() | JS | 无 | 成功返回打印机列表；失败-1 | WebSocket/HTTP接口 |
| printFile() | JS | 打印机名/文件路径 | 0成功/-1失败 | WebSocket/HTTP接口 |

#### 7.2.4 手写板
| 接口 | 语言 | 入参 | 返回值 | 备注 |
| ---- | ---- | ---- | ---- | ---- |
| signOpen(devpath) | JS | devpath：设备路径 | 0成功/-1失败 | WebSocket/HTTP接口 |
| signClose(devpath) | JS | devpath：设备路径 | 0成功/-1失败 | WebSocket/HTTP接口 |
| signBegin() | JS | 无 | 成功返回签字base64；失败-1 | WebSocket/HTTP接口 |

#### 7.2.5 高拍仪
| 接口 | 语言 | 入参 | 返回值 | 备注 |
| ---- | ---- | ---- | ---- | ---- |
| cameraOpen() | JS | 无 | 成功返回照片base64；失败-1 | WebSocket/HTTP接口 |

---

## 8 桌面环境SDK
安装命令：`sudo apt install libkysdk-desktop libkysdk-desktop-dev`
### 8.1 声音模块
安装：`sudo apt install libkysdk-soundeffects libkysdk-soundeffects-dev`
#### 8.1.1 音效
头文件：`#include "ksoundeffects.h"`，命名空间：`kdk`
```cpp
enum SoundType{
    AUDIO_VOLUME_CHANGE,BATTERY_LOW,COMPLETE,DEVICE_ADDED_FAILED,
    DEVICE_REMOVED,DEVICE_ADDED,DIALOG_ERROR,DIALOG_WARNING,
    NOTIFICATION_GENERAL,NOTIFICATION_SPECIAL,OPERATION_FILE,
    OPERATION_UNSUPPORTED,POWER_PLUG,SCREEN_CAPTURE,
    SCREEN_RECORD,START_UP,TRASH_EMPTY
};
static void playSound(SoundType type); // 播放系统音效
```

### 8.2 通知模块
安装：`sudo apt install libkysdk-notification libkysdk-notification-dev`
#### 8.2.1 通知
```cpp
// 显示时长枚举
enum SoundType{ Default = -1, AllTheTime = 0 };
uint notify(); // 发送通知，返回ID
void setDefaultAction(const QString& appName); // 设置默认跳转
void addAction(const QString& appName, const QString& text); // 添加按钮(最多3个)
void setShowTime(int milliseconds); // 设置时长
void setAppName(const QString& appName); // 设置应用名
void setBodyText(const QString& bodyText); // 设置内容
void setSummary(const QString& summary); // 设置标题
void setAppIcon(const QString& iconName); // 设置图标(系统图标)
void setReplaceId(const uint id); // 更新通知
static void closeNotification(uint id); // 关闭通知
```

### 8.3 快捷键模块
安装：`sudo apt install libkysdk-shortcut libkysdk-shortcut-dev`
#### 8.3.1 快捷键
```c
// 错误码
#define KYSDK_SUCCESS 0
#define KYSDK_SHORTCUT_NAME_ERROR -1
#define KYSDK_SHORTCUT_KEY_ERROR -2
#define KYSDK_SHORTCUT_ACTION_ERROR -3
#define KYSDK_SHORTCUT_NOT_EXISTS -4
#define KYSDK_SHORTCUT_EXISTED -5

int kdk_shortcut_create_global_shortcut(const char *name, const char *key, const char *action); // 创建
int kdk_shortcut_delete_global_shortcut(const char *name); // 删除
int kdk_shortcut_global_shortcut_is_available(const char *key); // 检查可用性
int kdk_shortcut_set_global_shortcut(const char *name, const char *key, const char *action); // 修改
KYSDKGlobalShortcutInfoList *kdk_shortcut_get_global_shortcuts(); // 获取全部
KYSDKGlobalShortcutInfoList *kdk_shortcut_get_global_shortcuts_by_key(const char *key); // 按key获取
void kdk_shortcut_destroy_info_list(KYSDKGlobalShortcutInfoList *list); // 释放
const char *kdk_shortcut_key_combination_to_string(unsigned int key); // 键值转字符串
unsigned int kdk_shortcut_string_to_key_combination(const char* key); // 字符串转键值
```

### 8.4 应用行为模块
安装：`sudo apt install libkysdk-appmanager libkysdk-appmanager-dev`
#### 8.4.1 应用行为
```cpp
enum KAppType{ AUDIO,VIDEO,IMAGE,TEXT,BROWSER,EMAIL };
QList<AppInfo*> getApplications(); // 获取所有应用
QList<AppInfo*> getApplicationByMime(const QString &mimeType); // 按mime查找
QList<AppInfo*> getAutoStartApplications(); // 获取自启应用
bool addAutoStartApplication(const QString &desktopFullPath); // 添加自启
bool removeAutoStartApplication(const QString &desktop); // 删除自启
AppInfo* getDefaultApplicationByMime(const QString &mimeType); // 按mime默认应用
AppInfo* getDefaultApplicationByType(int type); // 按类型默认应用
bool setDefaultApplicationByMime(const QString &desktopFullPath, const QString &mimeType); // 设置mime默认
bool setDefaultApplicationByType(const QString &desktopFullPath, int type); // 设置类型默认
```

### 8.5 主题模块
安装：`sudo apt install libkysdk-thememanager libkysdk-thememanager-dev`
#### 8.5.1 主题
```cpp
QString getUkccGlobalTheme(); // 获取当前主题
QStringList getSupportSystemStyle(); // 获取支持主题
QString getSystemThemeColor(); // 获取强调色
int getSystemFontSize(); // 获取字体大小
bool setSystemStyle(const QString &style); // 设置主题
bool setSystemFont(const QString &font); // 设置字体
bool setSystemFontSize(int size); // 设置字体大小
bool setSystemThemeColor(const QString &color); // 设置强调色(default/daybreakBlue等)
bool setPanelSpecialEffect(bool effect); // 窗口特效(true开/false关)
bool setTransparency(double tran); // 设置透明度
```

---

## 9 AI SDK
### 9.1 概述
麒麟AI SDK统一封装**C语言接口**，屏蔽模型差异，分为**传统AI、生成式AI**
- 传统AI：文字识别、音频处理、向量化
- 生成式AI：文本生成、图像生成

### 9.2 部署方式
#### 9.2.1 前提条件
- 银河麒麟2503版本
- 已在`设置->AI模块管理`安装AI子系统
#### 9.2.2 安装部署
`sudo apt-get install xxx`
#### 9.2.3 端侧适配机型
- 联想开天M90f G1s：飞腾D3000+16G+Arise-GT10C0t+512G
- 联想开天M90h G1t：海光C86-3G+16G+Arise-GT10C0t+512G
- 联想开天P90z G1t：兆芯KX-7000+16G+Arise-GT10C0t+1T

### 9.3 API使用流程
1. 创建会话实例
2. 初始化会话（失败处理错误）
3. 设置结果回调
4. 调用业务接口
5. 串行执行任务，多会话实现并发

### 9.4 传统AI能力接口
#### 9.4.1 文字识别
安装：`sudo apt install libkysdk-coreai-vision-dev`
```c
// 会话
TextRecognitionSession *text_recognition_create_session();
int text_recognition_init_session(TextRecognitionSession *session);
void text_recognition_destroy_session(TextRecognitionSession **session);
void text_recognition_result_set_callback(TextRecognitionSession *session, TextRecognitionResultCallback callback, void *user_data);

// 配置
TextRecognitionModelConfig *text_recognition_model_config_create();
void text_recognition_model_config_destroy(TextRecognitionModelConfig **config);
void text_recognition_model_config_set_name(TextRecognitionModelConfig *config, const char *name);
void text_recognition_model_config_set_deploy_type(TextRecognitionModelConfig *config, ModelDeployType type);

// 结果解析
const char *text_line_get_value(TextLine *text_line);
PixelPoint *text_line_get_corner_points(TextLine *text_line, int *point_number);
const char *text_recognition_result_get_value(TextRecognitionResult *result);
TextLine **text_recognition_result_get_text_lines(TextRecognitionResult *result, int *line_count);
int text_recognition_result_get_error_code(TextRecognitionResult *result);
const char *text_recognition_result_get_error_message(TextRecognitionResult *result);

// 错误码
typedef enum { OCR_IMAGE_ERROR = 100, OCR_PARAM_INVALID } OcrErrorCode;
```

#### 9.4.2 音频处理
安装：`sudo apt install libkysdk-coreai-speech-dev`
支持**流式/非流式识别、语音合成、发言人识别**，仅云端支持
```c
// 语音识别会话
SpeechRecognitionSession *speech_recognizer_create_session();
int speech_recognizer_init_session(SpeechRecognitionSession *session);
void speech_recognizer_destroy_session(SpeechRecognitionSession **session);
void speech_recognizer_result_set_callback(SpeechRecognitionSession *session, SpeechRecognitionResultCallback callback, void *user_data);

// 语音合成会话
SpeechSynthesizerSession *speech_synthesizer_create_session();
int speech_synthesizer_init_session(SpeechSynthesizerSession *session);
void speech_synthesizer_destroy_session(SpeechSynthesizerSession **session);
void speech_synthesizer_result_set_callback(SpeechSynthesizerSession *session, SpeechSynthesisResultCallback callback, void *user_data);

// 错误码
typedef enum {
    SPEECH_RECOGNITION_AUDIO_DATA_SIZE_INVALID = 100,
    SPEECH_SYNTHESIS_TEXT_LENGTH_INVALID,
    SPEECH_PARAM_INVALID,
    SPEECH_DEFAULT_MICROPHONE_INVALID,
    SPEECH_UNKNOWN_ERROR,
    SPEECH_UNSUPPORTED_LANGUAGE
} SpeechErrorCode;
```

#### 9.4.3 向量化
安装：`sudo apt install libkylin-coreai-embedding-dev`
支持**文本、图像向量化**
```c
// 文本向量化
TextEmbeddingSession *text_embedding_create_session();
int text_embedding_init_session(TextEmbeddingSession *session);
void text_embedding_destroy_session(TextEmbeddingSession **session);
bool text_embedding(TextEmbeddingSession *session, const char *text, EmbeddingResult **result);
void text_embedding_async(TextEmbeddingSession *session, const char *text, TextEmbeddingResultCallback callback, void *callback_user_data);

// 图像向量化
ImageEmbeddingSession *image_embedding_create_session();
int image_embedding_init_session(ImageEmbeddingSession *session);
void image_embedding_destroy_session(ImageEmbeddingSession **session);
bool image_embedding_by_image_file(ImageEmbeddingSession *session, const char *image_file, EmbeddingResult **result);

// 错误码
typedef enum {
    COREAI_EMBEDDING_SUCESS = 0,
    COREAI_EMBEDDING_INPUT_ERROR,
    COREAI_EMBEDDING_INIT_ERROR,
    COREAI_EMBEDDING_CONNECTION_ERROR,
    COREAI_EMBEDDING_RUNTIME_ERROR,
    COREAI_EMBEDDING_ERROR_UNKNOWN = 99
} CoreAiEmbeddingErrorCode;
```

### 9.5 生成式AI能力接口
#### 9.5.1 文本生成
安装：`sudo apt install libkysdk-genai-nlp-dev`
支持**文本生成、对话、历史消息、内置提示词**，云端/端侧模型
```c
// 会话
GenAiTextSession *genai_text_create_session();
int genai_text_init_session(GenAiTextSession *session);
void genai_text_destroy_session(GenAiTextSession **session);
void genai_text_result_set_callback(GenAiTextSession *session, ChatResultCallback callback, void *user_data);

// 模型配置
ChatModelConfig *chat_model_config_create();
void chat_model_config_destroy(ChatModelConfig **config);
void chat_model_config_set_name(ChatModelConfig *config, const char *model_name);
void chat_model_config_set_top_k(ChatModelConfig *config, double top_k);
void chat_model_config_set_deploy_type(ChatModelConfig *config, ModelDeployType type);

// 业务接口
void genai_text_generate_content_async(GenAiTextSession *session, const char *prompt);
void genai_text_chat_async(GenAiTextSession *session, const char *question);
void genai_text_chat_with_history_messages_async(GenAiTextSession *session, ChatMessage *history_messages);
void genai_text_set_chat_system_prompt(GenAiTextSession *session, const char *prompt);
void genai_text_set_chat_system_prompt_id(GenAiTextSession *session, PromptId prompt_id);
void genai_text_stop_chat(GenaiTextSession *session);

// 错误码
typedef enum { NLP_INPUT_INVALID = 100, NLP_PARAM_ERROR } GenAiTextErrorCode;
```

#### 9.5.2 图像生成
安装：`sudo apt install libkysdk-genai-vision-dev`
仅云端支持，支持**风格、分辨率、多语言**
```c
// 会话
GenAiImageSession *genai_image_create_session();
int genai_image_init_session(GenAiImageSession *session);
void genai_image_destroy_session(GenAiImageSession **session);
void genai_image_result_set_callback(GenAiTextSession *session, ImageResultCallback callback, void *user_data);

// 配置
ImageConfig *image_config_create();
void image_config_destroy(ImageConfig **config);
void image_config_set_generation_number(ImageConfig *config, int number);
void image_config_set_style(ImageConfig *config, const char *style);
void image_config_set_size(ImageConfig *config, ImageSize image_size);

// 业务接口
const char **genai_image_get_supported_image_style(GenAiImageSession *session, int *number);
const ImageSize *genai_image_get_supported_image_size(GenAiImageSession *session, int *number);
int genai_image_get_supported_image_number(GenAiImageSession *session);
void genai_image_generate_image_async(GenAiImageSession *session, const char *prompt);

// 错误码
typedef enum {
    VISION_INPUT_TEXT_LENGTH_INVALID = 100,
    VISION_IMAGE_STYLE_INVALID,
    VISION_IMAGE_SIZE_INVALID,
    VISION_IMAGE_NUMBER_INVALID,
    VISION_IMAGE_GENERATION_BLOCKED,
    VISION_IMAGE_GENERATION_FAILED
} GenAiVisionErrorCode;
```

### 9.6 通用错误码
```c
typedef enum {
    AISDK_NO_ERROR = 0,
    AISDK_NET_ERROR,
    AISDK_AUTHENTICATION_FAILURE,
    AISDK_RUNTIME_ERROR,
    AISDK_TOO_MANY_REQUESTS,
    AISDK_SERVICE_ERROR,
    AISDK_SERVICE_TIMEOUT,
    AISDK_BAD_REQUEST,
    AISDK_MODEL_RUN_FAILED,
    AISDK_MODEL_RUN_TIME_OUT,
    AISDK_MODEL_NOT_FOUND,
} AiSdkCommonErrorCode;
```

### 9.7 AI SDK相关demo
`kylin ai sdk demo`

---

## 10 专用名词解释
1. **SDK**：软件开发工具包，为特定软件/框架/硬件/OS开发的工具集合
2. **封装**：隐藏属性与实现，仅暴露接口，数据与操作结合为类
3. **CPU**：中央处理器，系统运算与控制核心
4. **x86-64**：x86架构64位拓展，兼容16/32位
5. **主频**：CPU时钟频率，反映运算速度
6. **虚拟化**：单CPU模拟多CPU，支持多系统并行
7. **线程**：操作系统最小运算调度单位，包含于进程
8. **网卡**：计算机网络通讯硬件
9. **MAC地址**：网络设备唯一标识
10. **IPv4**：互联网通信协议第四版，广泛部署
11. **IPv6**：128位地址