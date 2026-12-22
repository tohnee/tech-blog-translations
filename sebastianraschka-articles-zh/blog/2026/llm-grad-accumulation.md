---
title: "在单 GPU 上用梯度累积微调大语言模型"
title_en: "Finetuning Large Language Models On A Single GPU Using Gradient Accumulation"
date: 2023-03-28
source: https://sebastianraschka.com/blog/2023/llm-grad-accumulation.html
crawled: 2026-11-27
translated: 2026-12-22
---

# 在单 GPU 上用梯度累积微调大语言模型

> 原文：[Finetuning Large Language Models On A Single GPU Using Gradient Accumulation](https://sebastianraschka.com/blog/2023/llm-grad-accumulation.html) · Sebastian Raschka

此前，我[分享过一篇使用多 GPU 训练策略来加速大语言模型微调的文章](https://sebastianraschka.com/blog/2023/pytorch-faster.html)。这些策略中有不少都包含模型分片（model sharding）或张量分片（tensor sharding）之类的机制，把模型权重和计算分布到不同设备上，以绕开 GPU 显存的限制。

然而，我们中的许多人并没有多 GPU 资源可用。所以，这篇文章要讲的是一个简单的技术，它在 GPU 显存吃紧时是训练更大批大小（batch size）模型的绝佳替代方案：梯度累积（gradient accumulation）。

## 用 BLOOM 做分类微调

假设我们想把一个最新的预训练大语言模型用到文本分类这样的下游任务上。我们将使用 [BLOOM](https://arxiv.org/abs/2211.05100)，它是 GPT-3 的开源替代品。具体来说，我们用的是「只有」5.6 亿参数的 BLOOM 版本——它应该毫无压力地装进常规 GPU 的显存（作为参照，Google Colab 免费版的 GPU 有 15 Gb 显存）。

不过，如果我们直接拿来就用，训练过程中就会碰到问题：训练（/微调）期间显存会爆掉；我们发现训练这个模型的唯一办法是用批大小 1。

![批大小为 1](/images/blog/2023/llm-grad-accumulation/batch-size-1.webp)

下面是用批大小 1 对 BLOOM 做目标分类任务微调的代码。（你也可以[在这里从 GitHub 下载完整代码](https://github.com/rasbt/gradient-accumulation-blog/blob/main/src/1_batchsize-1.py)。注意，你可以把这段代码直接复制粘贴到 Google Colab 里。不过，你还得把[配套的 local\_dataset\_utilities.py](https://github.com/rasbt/gradient-accumulation-blog/blob/main/src/local_dataset_utilities.py) 文件拖拽到同一目录下，因为我们要从这个文件导入一些数据集工具函数。）

```
# pip install torch lightning matplotlib pandas torchmetrics watermark transformers datasets -U

import os
import os.path as op
import time

from datasets import load_dataset
from lightning import Fabric
import torch
from torch.utils.data import DataLoader
import torchmetrics
from transformers import AutoTokenizer
from transformers import AutoModelForSequenceClassification
from watermark import watermark

from local_dataset_utilities import download_dataset, load_dataset_into_to_dataframe, partition_dataset
from local_dataset_utilities import IMDBDataset

def tokenize_text(batch):
    return tokenizer(batch["text"], truncation=True, padding=True, max_length=1024)

def train(num_epochs, model, optimizer, train_loader, val_loader, fabric):

    for epoch in range(num_epochs):
        train_acc = torchmetrics.Accuracy(
            task="multiclass", num_classes=2).to(fabric.device)

        for batch_idx, batch in enumerate(train_loader):
            model.train()

            ### FORWARD AND BACK PROP   
            outputs = model(
                batch["input_ids"],
                attention_mask=batch["attention_mask"],
                labels=batch["label"]
            ) 

            fabric.backward(outputs["loss"])

            ### UPDATE MODEL PARAMETERS
            optimizer.step()
            optimizer.zero_grad()

            ### LOGGING
            if not batch_idx % 300:
                print(f"Epoch: {epoch+1:04d}/{num_epochs:04d} "
                      f"| Batch {batch_idx:04d}/{len(train_loader):04d} "
                      f"| Loss: {outputs['loss']:.4f}")

            model.eval()
            with torch.no_grad():
                predicted_labels = torch.argmax(outputs["logits"], 1)
                train_acc.update(predicted_labels, batch["label"])

        ### MORE LOGGING
        model.eval()
        with torch.no_grad():
            val_acc = torchmetrics.Accuracy(task="multiclass", num_classes=2).to(fabric.device)
            for batch in val_loader:
                outputs = model(
                    batch["input_ids"],
                    attention_mask=batch["attention_mask"],
                    labels=batch["label"]
                )
                predicted_labels = torch.argmax(outputs["logits"], 1)
                val_acc.update(predicted_labels, batch["label"])

            print(f"Epoch: {epoch+1:04d}/{num_epochs:04d} "
                  f"| Train acc.: {train_acc.compute()*100:.2f}% "
                  f"| Val acc.: {val_acc.compute()*100:.2f}%"
                  )
            train_acc.reset(), val_acc.reset()

if __name__ == "__main__":

    print(watermark(packages="torch,lightning,transformers", python=True))
    print("Torch CUDA available?", torch.cuda.is_available())
    device = "cuda" if torch.cuda.is_available() else "cpu"

    torch.manual_seed(123)
    # torch.use_deterministic_algorithms(True)

    ##########################
    ### 1 Loading the Dataset
    ##########################
    download_dataset()
    df = load_dataset_into_to_dataframe()
    if not (op.exists("train.csv") and op.exists("val.csv") and op.exists("test.csv")):
        partition_dataset(df)

    imdb_dataset = load_dataset(
        "csv",
        data_files={
            "train": "train.csv",
            "validation": "val.csv",
            "test": "test.csv",
        },
    )

    #########################################
    ### 2 Tokenization and Numericalization
    #########################################

    tokenizer = AutoTokenizer.from_pretrained("bigscience/bloom-560m", max_length=1024)
    print("Tokenizer input max length:", tokenizer.model_max_length, flush=True)
    print("Tokenizer vocabulary size:", tokenizer.vocab_size, flush=True)

    print("Tokenizing ...", flush=True)
    imdb_tokenized = imdb_dataset.map(tokenize_text, batched=True, batch_size=None)
    del imdb_dataset
    imdb_tokenized.set_format("torch", columns=["input_ids", "attention_mask", "label"])
    os.environ["TOKENIZERS_PARALLELISM"] = "false"

    #########################################
    ### 3 Set Up DataLoaders
    #########################################

    train_dataset = IMDBDataset(imdb_tokenized, partition_key="train")
    val_dataset = IMDBDataset(imdb_tokenized, partition_key="validation")
    test_dataset = IMDBDataset(imdb_tokenized, partition_key="test")

    train_loader = DataLoader(
        dataset=train_dataset,
        batch_size=1,
        shuffle=True, 
        num_workers=4,
        drop_last=True,
    )

    val_loader = DataLoader(
        dataset=val_dataset,
        batch_size=1,
        num_workers=4,
        drop_last=True,
    )

    test_loader = DataLoader(
        dataset=test_dataset,
        batch_size=1,
        num_workers=2,
        drop_last=True,
    )

    #########################################
    ### 4 Initializing the Model
    #########################################

    fabric = Fabric(accelerator="cuda", devices=1, precision="16-mixed")
    fabric.launch()

    model = AutoModelForSequenceClassification.from_pretrained(
        "bigscience/bloom-560m", num_labels=2)

    optimizer = torch.optim.Adam(model.parameters(), lr=5e-5)

    model, optimizer = fabric.setup(model, optimizer)
    train_loader, val_loader, test_loader = fabric.setup_dataloaders(
        train_loader, val_loader, test_loader)

    #########################################
    ### 5 Finetuning
    #########################################

    start = time.time()
    train(
        num_epochs=1,
        model=model,
        optimizer=optimizer,
        train_loader=train_loader,
        val_loader=val_loader,
        fabric=fabric,
    )

    end = time.time()
    elapsed = end-start
    print(f"Time elapsed {elapsed/60:.2f} min")

    with torch.no_grad():
        model.eval()
        test_acc = torchmetrics.Accuracy(
            task="multiclass", num_classes=2).to(fabric.device)
        for batch in test_loader:
            outputs = model(
                batch["input_ids"],
                attention_mask=batch["attention_mask"],
                labels=batch["label"]
            )
            predicted_labels = torch.argmax(outputs["logits"], 1)
            test_acc.update(predicted_labels, batch["label"])

    print(f"Test accuracy {test_acc.compute()*100:.2f}%")
```

旁注：我用 Fabric 是因为它让我在不同硬件上运行这段代码时可以灵活更改 GPU 数量和多 GPU 训练策略。它还让我们只需调整 precision 标志就能开启混合精度训练。在这个例子里，混合精度训练可以让训练速度提升至三倍，并把显存需求降低约 25%。

上面这段主代码是在 `if __name__ == "__main__"` 上下文中执行的。用 PyTorch 做多 GPU 训练跑 Python 脚本时推荐这种写法——尽管我们只用一块 GPU，这也是我们采用的一个最佳实践。然后，`if __name__ == "__main__"` 里接下来的三段代码负责数据加载：

* `# 1 Loading the Dataset`
* `# 2 Tokenization and Numericalization`
* `# 3 Setting Up DataLoaders`

在 `# 4 Initializing the Model` 部分，我们初始化模型。在 `# 5 Finetuning` 部分，我们调用 train 函数，有意思的地方就从这里开始。在 `train(...)` 函数里，我们实现的是标准的 PyTorch 循环。下面是核心训练循环的注释版。

![PyTorch 训练循环](/images/blog/2023/llm-grad-accumulation/pytorch-training-loop.webp)

批大小为 1 的问题在于梯度更新会极其不稳定（噪声极大），从下面训练模型时波动起伏的训练损失和糟糕的测试集表现就能看出来：

```
...
torch       : 2.0.0
lightning   : 2.0.0
transformers: 4.27.2

Torch CUDA available? True
...
Epoch: 0001/0001 | Batch 23700/35000 | Loss: 0.0969
Epoch: 0001/0001 | Batch 24000/35000 | Loss: 1.9902
Epoch: 0001/0001 | Batch 24300/35000 | Loss: 0.0395
Epoch: 0001/0001 | Batch 24600/35000 | Loss: 0.2546
Epoch: 0001/0001 | Batch 24900/35000 | Loss: 0.1128
Epoch: 0001/0001 | Batch 25200/35000 | Loss: 0.2661
Epoch: 0001/0001 | Batch 25500/35000 | Loss: 0.0044
Epoch: 0001/0001 | Batch 25800/35000 | Loss: 0.0067
Epoch: 0001/0001 | Batch 26100/35000 | Loss: 0.0468
Epoch: 0001/0001 | Batch 26400/35000 | Loss: 1.7139
Epoch: 0001/0001 | Batch 26700/35000 | Loss: 0.9570
Epoch: 0001/0001 | Batch 27000/35000 | Loss: 0.1857
Epoch: 0001/0001 | Batch 27300/35000 | Loss: 0.0090
Epoch: 0001/0001 | Batch 27600/35000 | Loss: 0.9790
Epoch: 0001/0001 | Batch 27900/35000 | Loss: 0.0503
Epoch: 0001/0001 | Batch 28200/35000 | Loss: 0.2625
Epoch: 0001/0001 | Batch 28500/35000 | Loss: 0.1010
Epoch: 0001/0001 | Batch 28800/35000 | Loss: 0.0035
Epoch: 0001/0001 | Batch 29100/35000 | Loss: 0.0009
Epoch: 0001/0001 | Batch 29400/35000 | Loss: 0.0234
Epoch: 0001/0001 | Batch 29700/35000 | Loss: 0.8394
Epoch: 0001/0001 | Batch 30000/35000 | Loss: 0.9497
Epoch: 0001/0001 | Batch 30300/35000 | Loss: 0.1437
Epoch: 0001/0001 | Batch 30600/35000 | Loss: 0.1317
Epoch: 0001/0001 | Batch 30900/35000 | Loss: 0.0112
Epoch: 0001/0001 | Batch 31200/35000 | Loss: 0.0073
Epoch: 0001/0001 | Batch 31500/35000 | Loss: 0.7393
Epoch: 0001/0001 | Batch 31800/35000 | Loss: 0.0512
Epoch: 0001/0001 | Batch 32100/35000 | Loss: 0.1337
Epoch: 0001/0001 | Batch 32400/35000 | Loss: 1.1875
Epoch: 0001/0001 | Batch 32700/35000 | Loss: 0.2727
Epoch: 0001/0001 | Batch 33000/35000 | Loss: 0.1545
Epoch: 0001/0001 | Batch 33300/35000 | Loss: 0.0022
Epoch: 0001/0001 | Batch 33600/35000 | Loss: 0.2681
Epoch: 0001/0001 | Batch 33900/35000 | Loss: 0.2467
Epoch: 0001/0001 | Batch 34200/35000 | Loss: 0.0620
Epoch: 0001/0001 | Batch 34500/35000 | Loss: 2.5039
Epoch: 0001/0001 | Batch 34800/35000 | Loss: 0.0131
Epoch: 0001/0001 | Train acc.: 75.11% | Val acc.: 78.62%
Time elapsed 69.97 min
Test accuracy 78.53%
```

既然我们没有多块 GPU 可用来做张量分片，那要怎样才能用更大的批大小训练模型呢？一个替代方案就是梯度累积，也就是对前面那个训练循环做一些修改。

## 什么是梯度累积？

梯度累积是一种在训练中「虚拟」增大批大小的方法，当可用 GPU 显存不足以容纳所需的批大小时非常有用。
在梯度累积中，梯度按较小的批次计算，并在多次迭代中累积（通常是求和或求平均），而不是每个批次之后都更新模型权重。一旦累积的梯度达到目标的「虚拟」批大小，就用累积起来的梯度更新模型权重。为了说明这一点，看看下面这个更新后的 PyTorch 训练循环。

![更新后的训练循环](/images/blog/2023/llm-grad-accumulation/updated-training-loop.webp)

（[完整脚本可在 GitHub 上获取。](https://github.com/rasbt/gradient-accumulation-blog/blob/main/src/2_batchsize-8.py)）

如果我们把 `accumulation_steps` 设为 2，那么 `zero_grad()` 和 `optimizer.step()` 只会每隔两个批次调用一次。因此，以 `accumulation_steps=2` 运行修改后的训练循环，效果等同于把批大小翻倍。

举个例子，如果我们想用批大小 256，但 GPU 显存只装得下批大小 64，我们可以对四个大小为 64 的批次做梯度累积。（处理完全部四个批次后，累积的梯度就等效于一个大小为 256 的批次。）这样我们就能有效地模拟更大的批大小，而无需更大的显存，也无需跨设备做张量分片。

不过我们必须记住：虽然梯度累积能帮助我们以更大的批大小训练模型，它并不会减少所需的总计算量。实际上，它有时反而会让训练过程稍微变慢，因为权重更新的频率降低了。尽管如此，它仍是一个很好的变通办法，帮助我们绕开「批大小太小导致更新噪声大」的限制。

比如，现在我们把上面那段批大小为 1 的代码用 8 步累积跑一遍，模拟批大小 8。代码可以在[这里](https://github.com/rasbt/gradient-accumulation-blog/blob/main/src/2_batchsize-8.py)下载。输出如下：

```
...
torch       : 2.0.0
lightning   : 2.0.0
transformers: 4.27.2

Torch CUDA available? True
...
Epoch: 0001/0001 | Batch 23700/35000 | Loss: 0.0168
Epoch: 0001/0001 | Batch 24000/35000 | Loss: 0.0006
Epoch: 0001/0001 | Batch 24300/35000 | Loss: 0.0152
Epoch: 0001/0001 | Batch 24600/35000 | Loss: 0.0003
Epoch: 0001/0001 | Batch 24900/35000 | Loss: 0.0623
Epoch: 0001/0001 | Batch 25200/35000 | Loss: 0.0010
Epoch: 0001/0001 | Batch 25500/35000 | Loss: 0.0001
Epoch: 0001/0001 | Batch 25800/35000 | Loss: 0.0047
Epoch: 0001/0001 | Batch 26100/35000 | Loss: 0.0004
Epoch: 0001/0001 | Batch 26400/35000 | Loss: 0.1016
Epoch: 0001/0001 | Batch 26700/35000 | Loss: 0.0021
Epoch: 0001/0001 | Batch 27000/35000 | Loss: 0.0015
Epoch: 0001/0001 | Batch 27300/35000 | Loss: 0.0008
Epoch: 0001/0001 | Batch 27600/35000 | Loss: 0.0060
Epoch: 0001/0001 | Batch 27900/35000 | Loss: 0.0001
Epoch: 0001/0001 | Batch 28200/35000 | Loss: 0.0426
Epoch: 0001/0001 | Batch 28500/35000 | Loss: 0.0012
Epoch: 0001/0001 | Batch 28800/35000 | Loss: 0.0025
Epoch: 0001/0001 | Batch 29100/35000 | Loss: 0.0025
Epoch: 0001/0001 | Batch 29400/35000 | Loss: 0.0000
Epoch: 0001/0001 | Batch 29700/35000 | Loss: 0.0495
Epoch: 0001/0001 | Batch 30000/35000 | Loss: 0.0164
Epoch: 0001/0001 | Batch 30300/35000 | Loss: 0.0067
Epoch: 0001/0001 | Batch 30600/35000 | Loss: 0.0037
Epoch: 0001/0001 | Batch 30900/35000 | Loss: 0.0005
Epoch: 0001/0001 | Batch 31200/35000 | Loss: 0.0013
Epoch: 0001/0001 | Batch 31500/35000 | Loss: 0.0112
Epoch: 0001/0001 | Batch 31800/35000 | Loss: 0.0053
Epoch: 0001/0001 | Batch 32100/35000 | Loss: 0.0012
Epoch: 0001/0001 | Batch 32400/35000 | Loss: 0.1365
Epoch: 0001/0001 | Batch 32700/35000 | Loss: 0.0210
Epoch: 0001/0001 | Batch 33000/35000 | Loss: 0.0374
Epoch: 0001/0001 | Batch 33300/35000 | Loss: 0.0007
Epoch: 0001/0001 | Batch 33600/35000 | Loss: 0.0341
Epoch: 0001/0001 | Batch 33900/35000 | Loss: 0.0259
Epoch: 0001/0001 | Batch 34200/35000 | Loss: 0.0005
Epoch: 0001/0001 | Batch 34500/35000 | Loss: 0.4792
Epoch: 0001/0001 | Batch 34800/35000 | Loss: 0.0003
Epoch: 0001/0001 | Train acc.: 78.67% | Val acc.: 87.28%
Time elapsed 51.37 min
Test accuracy 87.37%
```

正如我们从上面的结果所见，损失的波动比之前小了。而且测试集表现高出 10%！我们只把训练集过了一遍，所以每个训练样本只被见到一次。多跑几个 epoch 可能进一步提升预测表现，不过这个就留给读者作为练习了。

你可能还注意到，这段代码比之前批大小为 1 的代码跑得更快。用梯度累积把虚拟批大小增大到 8 之后，前向传播的次数不变。但由于我们每 8 个批次才更新一次模型，反向传播的次数变少了，这让我们在一个 epoch 内遍历样本的速度更快。

## 结论

梯度累积是这样一种技术：先累积多个小批次的梯度，再做一次权重更新，从而模拟更大的批大小。这种技术在可用显存有限、能装进显存的批大小很小的情况下很有帮助。

不过，设想一个你本来就能直接跑所需批大小的场景，也就是说可用显存足够容纳所需的批大小。在这种情况下，梯度累积可能就没有必要了。事实上，直接跑更大的批大小可能更高效，因为它带来更多并行度，也减少了训练模型所需的权重更新次数。

总结一下，梯度累积是一种有用的技术，可以减小「小批大小带来的噪声」对梯度更新精度的影响。它简单而有效，让我们能够绕开硬件限制。

供参考，本文配套的全部代码都可以在 GitHub 上[这里](https://github.com/rasbt/gradient-accumulation-blog/tree/main/src)获取。

## PS：还能跑得更快吗？

能，用 PyTorch 2.0 引入的 `torch.compile` 还能更快。只需要加上一小句 `model = torch.compile`，如下图所示。

![torch.compile](/images/blog/2023/llm-grad-accumulation/torch-compile.webp)

（[完整脚本可在 GitHub 上获取。](https://github.com/rasbt/gradient-accumulation-blog/blob/main/src/3_batchsize-8.py)）

在这个例子中，`torch.compile` 又省了 10 分钟，而且不影响建模表现：

```
Epoch: 0001/0001 | Batch 26400/35000 | Loss: 0.0320
Epoch: 0001/0001 | Batch 26700/35000 | Loss: 0.0010
Epoch: 0001/0001 | Batch 27000/35000 | Loss: 0.0006
Epoch: 0001/0001 | Batch 27300/35000 | Loss: 0.0015
Epoch: 0001/0001 | Batch 27600/35000 | Loss: 0.0157
Epoch: 0001/0001 | Batch 27900/35000 | Loss: 0.0015
Epoch: 0001/0001 | Batch 28200/35000 | Loss: 0.0540
Epoch: 0001/0001 | Batch 28500/35000 | Loss: 0.0035
Epoch: 0001/0001 | Batch 28800/35000 | Loss: 0.0016
Epoch: 0001/0001 | Batch 29100/35000 | Loss: 0.0015
Epoch: 0001/0001 | Batch 29400/35000 | Loss: 0.0008
Epoch: 0001/0001 | Batch 29700/35000 | Loss: 0.0877
Epoch: 0001/0001 | Batch 30000/35000 | Loss: 0.0232
Epoch: 0001/0001 | Batch 30300/35000 | Loss: 0.0014
Epoch: 0001/0001 | Batch 30600/35000 | Loss: 0.0032
Epoch: 0001/0001 | Batch 30900/35000 | Loss: 0.0004
Epoch: 0001/0001 | Batch 31200/35000 | Loss: 0.0062
Epoch: 0001/0001 | Batch 31500/35000 | Loss: 0.0032
Epoch: 0001/0001 | Batch 31800/35000 | Loss: 0.0066
Epoch: 0001/0001 | Batch 32100/35000 | Loss: 0.0017
Epoch: 0001/0001 | Batch 32400/35000 | Loss: 0.1485
Epoch: 0001/0001 | Batch 32700/35000 | Loss: 0.0324
Epoch: 0001/0001 | Batch 33000/35000 | Loss: 0.0155
Epoch: 0001/0001 | Batch 33300/35000 | Loss: 0.0007
Epoch: 0001/0001 | Batch 33600/35000 | Loss: 0.0049
Epoch: 0001/0001 | Batch 33900/35000 | Loss: 0.1170
Epoch: 0001/0001 | Batch 34200/35000 | Loss: 0.0002
Epoch: 0001/0001 | Batch 34500/35000 | Loss: 0.4201
Epoch: 0001/0001 | Batch 34800/35000 | Loss: 0.0018
Epoch: 0001/0001 | Train acc.: 78.39% | Val acc.: 86.84%
Time elapsed 43.33 min
Test accuracy 87.91%
```

注意，相比之前略有提升的准确率很可能只是随机性造成的。

![性能对比](/images/blog/2023/llm-grad-accumulation/performance-comp.webp)
